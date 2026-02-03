import uuid

from app.services.training_service import TrainingService
from app.models.data import DatasetVersion


class FakeQuery:
    def __init__(self, result):
        self.result = result

    def filter(self, *args, **kwargs):
        return self

    def first(self):
        return self.result


class FakeDB:
    def __init__(self, dataset_version=None):
        self.dataset_version = dataset_version
        self.added = None

    def query(self, _model):
        return FakeQuery(self.dataset_version)

    def add(self, obj):
        self.added = obj

    def commit(self):
        return None

    def refresh(self, obj):
        return None


def test_create_training_job_requires_dataset_version():
    db = FakeDB(dataset_version=None)
    service = TrainingService(db, str(uuid.uuid4()))
    try:
        service.create_job(
            name="job",
            dataset_version_id=uuid.uuid4(),
            base_model="mistral-7b",
        )
    except ValueError as exc:
        assert "Dataset version not found" in str(exc)
    else:
        raise AssertionError("Expected ValueError when dataset version missing")


def test_create_training_job_success():
    dataset_version = DatasetVersion(
        id=uuid.uuid4(),
        tenant_id=uuid.uuid4(),
        dataset_id=uuid.uuid4(),
        version="v1",
        storage_path="datasets/x",
    )
    db = FakeDB(dataset_version=dataset_version)
    service = TrainingService(db, str(dataset_version.tenant_id))
    job = service.create_job(
        name="job",
        dataset_version_id=dataset_version.id,
        base_model="mistral-7b",
    )
    assert job.name == "job"
    assert job.base_model == "mistral-7b"
