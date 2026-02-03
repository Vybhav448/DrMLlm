"""Seed a small end-to-end ML pipeline with saved results."""
import argparse
import io
import json
import os
import time
import uuid
from datetime import datetime
from urllib.parse import urlparse

import pandas as pd
from sklearn.datasets import load_iris, load_wine
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
import joblib

from app.core.database import SessionLocal, set_rls_tenant
from app.core.storage import StorageManager
from app.services.tenant_service import TenantService
from app.services.data_service import DataService
from app.services.model_service import ModelService
from app.models.project import Project
from app.models.experiment import Experiment, ExperimentRun, Metric
from app.models.data import DataFormat, Dataset, DatasetVersion
from app.models.model import (
    ModelType,
    ModelFramework,
    ServingBackend,
    DeploymentStatus,
    ModelDeployment,
    Model,
    ModelVersion,
)


def apply_rls(db, tenant_id: str):
    set_rls_tenant(db, tenant_id)


def build_name(base: str, suffix: str) -> str:
    return f"{base} {suffix}".strip() if suffix else base


LOG_PATH = r"c:\Users\chakr\Documents\git_projects\bucket_list\langgraph-production-mastery\.cursor\debug.log"


def log_debug(payload: dict) -> None:
    try:
        os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)
        with open(LOG_PATH, "a", encoding="utf-8") as handle:
            handle.write(json.dumps(payload) + "\n")
    except Exception:
        pass


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Seed demo data for DrMLlm.")
    parser.add_argument("--tenant-name", default="Demo Tenant")
    parser.add_argument("--tenant-slug", default="demo")
    parser.add_argument("--tenant-description", default="Local demo tenant")
    parser.add_argument("--project-name", default="Iris Demo Project")
    parser.add_argument("--dataset-name", default="Iris Dataset")
    parser.add_argument("--model-name", default="Iris Classifier")
    parser.add_argument("--deployment-name", default="Iris Classifier Deployment")
    parser.add_argument("--experiment-name", default="Iris Experiment")
    parser.add_argument("--run-number", type=int, default=1)
    parser.add_argument("--suffix", default="", help="Optional suffix for names.")
    return parser.parse_args()


def main():
    args = parse_args()
    # #region agent log
    parsed_db = urlparse(os.environ.get("DATABASE_URL", ""))
    log_debug(
        {
            "sessionId": "debug-session",
            "runId": "seed-run1",
            "hypothesisId": "H1",
            "location": "seed_e2e.py:main",
            "message": "Seed start",
            "data": {
                "tenant_slug": args.tenant_slug,
                "tenant_name": args.tenant_name,
                "db_host": parsed_db.hostname,
                "db_port": parsed_db.port,
                "db_set": bool(os.environ.get("DATABASE_URL")),
                "s3_endpoint": os.environ.get("S3_ENDPOINT"),
                "s3_set": bool(os.environ.get("S3_ENDPOINT")),
            },
            "timestamp": int(time.time() * 1000),
        }
    )
    # #endregion
    db = SessionLocal()
    storage = StorageManager()
    try:
        tenant_service = TenantService(db)
        # #region agent log
        log_debug(
            {
                "sessionId": "debug-session",
                "runId": "seed-run1",
                "hypothesisId": "H2",
                "location": "seed_e2e.py:tenant_lookup",
                "message": "Looking up tenant",
                "data": {"tenant_slug": args.tenant_slug},
                "timestamp": int(time.time() * 1000),
            }
        )
        # #endregion
        tenant = tenant_service.get_tenant_by_slug(args.tenant_slug)
        # #region agent log
        log_debug(
            {
                "sessionId": "debug-session",
                "runId": "seed-run1",
                "hypothesisId": "H2",
                "location": "seed_e2e.py:tenant_lookup",
                "message": "Tenant lookup complete",
                "data": {"found": bool(tenant)},
                "timestamp": int(time.time() * 1000),
            }
        )
        # #endregion
        if not tenant:
            tenant = tenant_service.create_tenant(
                name=build_name(args.tenant_name, args.suffix),
                slug=args.tenant_slug,
                description=args.tenant_description,
            )

        tenant_id = str(tenant.id)

        apply_rls(db, tenant_id)
        project_name = build_name(args.project_name, args.suffix)
        project = (
            db.query(Project)
            .filter(
                Project.tenant_id == uuid.UUID(tenant_id),
                Project.name == project_name,
            )
            .first()
        )
        if not project:
            project = Project(
                id=uuid.uuid4(),
                tenant_id=uuid.UUID(tenant_id),
                name=project_name,
                description="Seed project for end-to-end demo",
            )
            db.add(project)
            db.commit()
            db.refresh(project)

        def train_model(df: pd.DataFrame, kind: str) -> tuple[object, float, int]:
            X = df.drop(columns=["target"])
            y = df["target"]
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.2, random_state=42
            )
            if kind == "rf":
                model = RandomForestClassifier(n_estimators=200, random_state=42)
            else:
                model = LogisticRegression(max_iter=200)
            model.fit(X_train, y_train)
            accuracy = model.score(X_test, y_test)
            return model, accuracy, len(X_test)

        datasets_spec = [
            {
                "key": "iris",
                "name": build_name(args.dataset_name, args.suffix),
                "description": "Iris classification dataset",
                "loader": load_iris,
                "models": [
                    {
                        "key": "lr",
                        "name": build_name("Iris Logistic Regression", args.suffix),
                        "description": "Logistic regression classifier for iris",
                        "kind": "lr",
                    },
                    {
                        "key": "rf",
                        "name": build_name("Iris Random Forest", args.suffix),
                        "description": "Random forest classifier for iris",
                        "kind": "rf",
                    },
                ],
            },
            {
                "key": "wine",
                "name": build_name("Wine Dataset", args.suffix),
                "description": "Wine classification dataset",
                "loader": load_wine,
                "models": [
                    {
                        "key": "lr",
                        "name": build_name("Wine Logistic Regression", args.suffix),
                        "description": "Logistic regression classifier for wine",
                        "kind": "lr",
                    },
                    {
                        "key": "rf",
                        "name": build_name("Wine Random Forest", args.suffix),
                        "description": "Random forest classifier for wine",
                        "kind": "rf",
                    },
                ],
            },
        ]

        experiment_map = {
            ("iris", "lr"): build_name(args.experiment_name, args.suffix),
            ("wine", "lr"): build_name("Wine Experiment", args.suffix),
            ("iris", "rf"): build_name("Iris RF Experiment", args.suffix),
        }

        dataset_summaries = []
        model_summaries = []
        experiment_summaries = []
        deployment_summaries = []

        for dataset_spec in datasets_spec:
            df = dataset_spec["loader"](as_frame=True).frame

            apply_rls(db, tenant_id)
            data_service = DataService(db, tenant_id)
            dataset = (
                db.query(Dataset)
                .filter(
                    Dataset.tenant_id == uuid.UUID(tenant_id),
                    Dataset.project_id == project.id,
                    Dataset.name == dataset_spec["name"],
                )
                .first()
            )
            if not dataset:
                dataset = data_service.create_dataset(
                    name=dataset_spec["name"],
                    project_id=project.id,
                    description=dataset_spec["description"],
                    format=DataFormat.CSV,
                )

            dataset_version = (
                db.query(DatasetVersion)
                .filter(
                    DatasetVersion.dataset_id == dataset.id,
                    DatasetVersion.tenant_id == uuid.UUID(tenant_id),
                    DatasetVersion.version == "v1",
                )
                .first()
            )
            if not dataset_version:
                csv_bytes = io.BytesIO()
                df.to_csv(csv_bytes, index=False)
                csv_bytes.seek(0)
                csv_bytes.name = f"{dataset_spec['key']}.csv"
                dataset_version = data_service.upload_dataset_version(
                    dataset_id=dataset.id,
                    file_obj=csv_bytes,
                    version="v1",
                    commit_message=f"Initial {dataset_spec['key']} dataset",
                )

            dataset_summaries.append(
                {"name": dataset.name, "id": str(dataset.id), "version": str(dataset_version.id)}
            )

            for model_spec in dataset_spec["models"]:
                model_obj, accuracy, sample_count = train_model(df, model_spec["kind"])
                model_bytes = io.BytesIO()
                joblib.dump(model_obj, model_bytes)
                model_bytes.seek(0)
                model_bytes.name = f"{dataset_spec['key']}_{model_spec['key']}_model.joblib"

                apply_rls(db, tenant_id)
                model_service = ModelService(db, tenant_id)
                registered_model = (
                    db.query(Model)
                    .filter(
                        Model.tenant_id == uuid.UUID(tenant_id),
                        Model.project_id == project.id,
                        Model.name == model_spec["name"],
                    )
                    .first()
                )
                if not registered_model:
                    registered_model = model_service.create_model(
                        name=model_spec["name"],
                        model_type=ModelType.CLASSIFICATION,
                        framework=ModelFramework.SKLEARN,
                        project_id=project.id,
                        description=model_spec["description"],
                    )

                model_version = (
                    db.query(ModelVersion)
                    .filter(
                        ModelVersion.model_id == registered_model.id,
                        ModelVersion.tenant_id == uuid.UUID(tenant_id),
                        ModelVersion.version == "v1",
                    )
                    .first()
                )
                if not model_version:
                    model_version = model_service.upload_model_version(
                        model_id=registered_model.id,
                        file_obj=model_bytes,
                        version="v1",
                        dataset_version_id=dataset_version.id,
                        model_card={"metrics": {"accuracy": accuracy}},
                    )

                eval_payload = {
                    "accuracy": accuracy,
                    "timestamp": datetime.utcnow().isoformat(),
                    "samples": sample_count,
                }
                eval_bytes = io.BytesIO(json.dumps(eval_payload, indent=2).encode("utf-8"))
                eval_path = f"results/{project.id}/{dataset_spec['key']}_{model_spec['key']}_eval.json"
                storage.upload_file(tenant_id, eval_path, eval_bytes, content_type="application/json")

                experiment_key = (dataset_spec["key"], model_spec["key"])
                if experiment_key in experiment_map:
                    apply_rls(db, tenant_id)
                    experiment = (
                        db.query(Experiment)
                        .filter(
                            Experiment.tenant_id == uuid.UUID(tenant_id),
                            Experiment.project_id == project.id,
                            Experiment.name == experiment_map[experiment_key],
                        )
                        .first()
                    )
                    if not experiment:
                        experiment = Experiment(
                            id=uuid.uuid4(),
                            tenant_id=uuid.UUID(tenant_id),
                            project_id=project.id,
                            name=experiment_map[experiment_key],
                            description=f"Training + evaluation run for {model_spec['name']}",
                        )
                        db.add(experiment)
                        db.commit()
                        db.refresh(experiment)

                    run = (
                        db.query(ExperimentRun)
                        .filter(
                            ExperimentRun.experiment_id == experiment.id,
                            ExperimentRun.run_number == args.run_number,
                        )
                        .first()
                    )
                    if not run:
                        run = ExperimentRun(
                            id=uuid.uuid4(),
                            experiment_id=experiment.id,
                            tenant_id=uuid.UUID(tenant_id),
                            run_number=args.run_number,
                            status="completed",
                            artifact_path=eval_path,
                            model_path=model_version.storage_path,
                            finished_at=datetime.utcnow(),
                        )
                        db.add(run)
                        db.commit()
                        db.refresh(run)

                    metric = (
                        db.query(Metric)
                        .filter(
                            Metric.run_id == run.id,
                            Metric.name == "accuracy",
                        )
                        .first()
                    )
                    if not metric:
                        metric = Metric(
                            id=uuid.uuid4(),
                            run_id=run.id,
                            tenant_id=uuid.UUID(tenant_id),
                            name="accuracy",
                            value=accuracy,
                        )
                        db.add(metric)
                        db.commit()

                    experiment_summaries.append(
                        {
                            "name": experiment.name,
                            "id": str(experiment.id),
                            "run": str(run.id),
                        }
                    )

                deployment_name = build_name(f"{model_spec['name']} Deployment", args.suffix)
                deployment = (
                    db.query(ModelDeployment)
                    .filter(
                        ModelDeployment.tenant_id == uuid.UUID(tenant_id),
                        ModelDeployment.name == deployment_name,
                    )
                    .first()
                )
                if not deployment:
                    deployment = ModelDeployment(
                        id=uuid.uuid4(),
                        tenant_id=uuid.UUID(tenant_id),
                        model_id=registered_model.id,
                        model_version_id=model_version.id,
                        name=deployment_name,
                        backend=ServingBackend.GENERIC_ML,
                        endpoint_url=f"local://generic/{registered_model.id}",
                        status=DeploymentStatus.RUNNING,
                    )
                    db.add(deployment)
                    db.commit()

                model_summaries.append(
                    {
                        "name": registered_model.name,
                        "id": str(registered_model.id),
                        "version": str(model_version.id),
                        "accuracy": accuracy,
                    }
                )
                deployment_summaries.append(
                    {"name": deployment.name, "id": str(deployment.id)}
                )

        print("Seed complete:")
        print(f"Tenant: {tenant.id}")
        print(f"Project: {project.id}")
        print("Datasets:")
        for item in dataset_summaries:
            print(f"- {item['name']} ({item['id']}) v1={item['version']}")
        print("Models:")
        for item in model_summaries:
            print(f"- {item['name']} ({item['id']}) v1={item['version']} acc={item['accuracy']:.4f}")
        print("Experiments:")
        for item in experiment_summaries:
            print(f"- {item['name']} ({item['id']}) run={item['run']}")
        print("Deployments:")
        for item in deployment_summaries:
            print(f"- {item['name']} ({item['id']})")

    except Exception as exc:
        # #region agent log
        log_debug(
            {
                "sessionId": "debug-session",
                "runId": "seed-run1",
                "hypothesisId": "H5",
                "location": "seed_e2e.py:error",
                "message": "Seed failed",
                "data": {"error": str(exc), "type": exc.__class__.__name__},
                "timestamp": int(time.time() * 1000),
            }
        )
        # #endregion
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
