"""Celery tasks for training jobs"""
import io
import os
import uuid
import tempfile
import shutil
from datetime import datetime
from typing import Dict, Any

from app.workers.celery_app import celery_app
from app.core.database import SessionLocal
from app.core.storage import StorageManager
from app.models.training import TrainingJob, TrainingStatus
from app.models.data import DatasetVersion, Dataset, DataFormat


@celery_app.task(name="drmlm.run_training_job")
def run_training_job(job_id: str, tenant_id: str) -> Dict[str, Any]:
    """Run a training job (stub implementation)."""
    db = SessionLocal()
    storage = StorageManager()
    try:
        job = db.query(TrainingJob).filter(
            TrainingJob.id == uuid.UUID(job_id),
            TrainingJob.tenant_id == uuid.UUID(tenant_id),
        ).first()
        if not job:
            return {"status": "not_found"}

        trainer_mode = job.config.get("trainer", "stub")
        if trainer_mode == "hf":
            return _run_hf_trainer(db, storage, job, tenant_id)

        # Default stub training
        model_bytes = io.BytesIO(b"trained-model-artifact")
        model_path = f"training/{job_id}/model.bin"
        storage.upload_file(tenant_id, model_path, model_bytes, content_type="application/octet-stream")

        logs_bytes = io.BytesIO(b"training logs placeholder")
        logs_path = f"training/{job_id}/logs.txt"
        storage.upload_file(tenant_id, logs_path, logs_bytes, content_type="text/plain")

        job.output_model_path = model_path
        job.logs_path = logs_path
        job.metrics = {"loss": 0.1, "accuracy": 0.9}
        job.status = TrainingStatus.COMPLETED
        job.finished_at = datetime.utcnow()
        db.commit()
        return {"status": "completed", "model_path": model_path}
    except Exception as exc:
        job = db.query(TrainingJob).filter(
            TrainingJob.id == uuid.UUID(job_id),
            TrainingJob.tenant_id == uuid.UUID(tenant_id),
        ).first()
        if job:
            job.status = TrainingStatus.FAILED
            job.finished_at = datetime.utcnow()
            db.commit()
        return {"status": "failed", "error": str(exc)}
    finally:
        db.close()


def _run_hf_trainer(
    db: SessionLocal,
    storage: StorageManager,
    job: TrainingJob,
    tenant_id: str,
) -> Dict[str, Any]:
    """Run a Hugging Face Trainer fine-tuning job."""
    try:
        from datasets import load_dataset
        from transformers import (
            AutoTokenizer,
            AutoModelForCausalLM,
            TrainingArguments,
            Trainer,
            DataCollatorForLanguageModeling,
        )
        from peft import LoraConfig, get_peft_model, TaskType
    except ImportError as exc:
        raise RuntimeError("HF fine-tuning requires datasets, transformers, and peft") from exc

    dataset_version = db.query(DatasetVersion).filter(
        DatasetVersion.id == job.dataset_version_id,
        DatasetVersion.tenant_id == uuid.UUID(tenant_id),
    ).first()
    if not dataset_version:
        raise RuntimeError("Dataset version not found")

    dataset = db.query(Dataset).filter(
        Dataset.id == dataset_version.dataset_id,
        Dataset.tenant_id == uuid.UUID(tenant_id),
    ).first()
    if not dataset:
        raise RuntimeError("Dataset not found")

    content = storage.download_file(tenant_id, dataset_version.storage_path)

    with tempfile.TemporaryDirectory() as tmpdir:
        if dataset.format == DataFormat.JSON:
            data_file = os.path.join(tmpdir, "data.jsonl")
            with open(data_file, "wb") as f:
                f.write(content)
            ds = load_dataset("json", data_files=data_file)
        elif dataset.format == DataFormat.CSV:
            data_file = os.path.join(tmpdir, "data.csv")
            with open(data_file, "wb") as f:
                f.write(content)
            ds = load_dataset("csv", data_files=data_file)
        elif dataset.format == DataFormat.TEXT:
            data_file = os.path.join(tmpdir, "data.txt")
            with open(data_file, "wb") as f:
                f.write(content)
            ds = load_dataset("text", data_files=data_file)
        else:
            raise RuntimeError(f"Unsupported dataset format for training: {dataset.format}")

        text_field = job.config.get("text_field", "text")
        model_name = job.base_model

        tokenizer = AutoTokenizer.from_pretrained(model_name, use_fast=True)
        if tokenizer.pad_token is None:
            tokenizer.pad_token = tokenizer.eos_token

        load_in_4bit = bool(job.config.get("lora", {}).get("mode") == "qlora")
        if load_in_4bit:
            try:
                import bitsandbytes  # noqa: F401
            except ImportError as exc:
                raise RuntimeError("QLoRA requires bitsandbytes to be installed") from exc
        model = AutoModelForCausalLM.from_pretrained(
            model_name,
            load_in_4bit=load_in_4bit,
        )

        lora_cfg = job.config.get("lora")
        if lora_cfg:
            lora = LoraConfig(
                r=int(lora_cfg.get("r", 8)),
                lora_alpha=int(lora_cfg.get("lora_alpha", 16)),
                lora_dropout=float(lora_cfg.get("lora_dropout", 0.1)),
                bias="none",
                task_type=TaskType.CAUSAL_LM,
            )
            model = get_peft_model(model, lora)

        def tokenize_fn(batch):
            texts = batch[text_field] if text_field in batch else batch[list(batch.keys())[0]]
            return tokenizer(texts, truncation=True, padding="max_length", max_length=job.config.get("max_length", 512))

        split = "train" if "train" in ds else list(ds.keys())[0]
        tokenized = ds[split].map(tokenize_fn, batched=True)

        args = TrainingArguments(
            output_dir=os.path.join(tmpdir, "output"),
            per_device_train_batch_size=int(job.hyperparameters.get("batch_size", 1)),
            num_train_epochs=float(job.hyperparameters.get("num_train_epochs", 1)),
            logging_steps=int(job.hyperparameters.get("logging_steps", 10)),
            save_steps=int(job.hyperparameters.get("save_steps", 50)),
            fp16=bool(job.hyperparameters.get("fp16", False)),
            report_to=[],
        )

        collator = DataCollatorForLanguageModeling(tokenizer=tokenizer, mlm=False)
        trainer = Trainer(
            model=model,
            args=args,
            train_dataset=tokenized,
            data_collator=collator,
        )
        trainer.train()

        model_dir = os.path.join(tmpdir, "model")
        os.makedirs(model_dir, exist_ok=True)
        model.save_pretrained(model_dir)
        tokenizer.save_pretrained(model_dir)

        archive_path = shutil.make_archive(os.path.join(tmpdir, "model"), "zip", model_dir)
        with open(archive_path, "rb") as f:
            model_path = f"training/{job.id}/model.zip"
            storage.upload_file(tenant_id, model_path, f, content_type="application/zip")

        logs_path = f"training/{job.id}/logs.txt"
        logs_bytes = io.BytesIO(b"hf trainer run complete")
        storage.upload_file(tenant_id, logs_path, logs_bytes, content_type="text/plain")

        job.output_model_path = model_path
        job.logs_path = logs_path
        job.metrics = {"loss": trainer.state.log_history[-1].get("loss")} if trainer.state.log_history else {}
        job.status = TrainingStatus.COMPLETED
        job.finished_at = datetime.utcnow()
        db.commit()
        return {"status": "completed", "model_path": model_path}
