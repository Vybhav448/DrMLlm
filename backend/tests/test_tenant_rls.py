from app.core.database import set_rls_tenant
from app.core.config import settings


class DummyDB:
    def __init__(self):
        self.calls = []

    def execute(self, stmt, params=None):
        self.calls.append((str(stmt), params))


def test_set_rls_tenant_sets_session_var():
    original_mode = settings.TENANT_ISOLATION_MODE
    try:
        settings.TENANT_ISOLATION_MODE = "rls"
        db = DummyDB()
        set_rls_tenant(db, "tenant-123")
        assert db.calls, "Expected SET LOCAL call"
        assert "SET LOCAL app.tenant_id" in db.calls[0][0]
    finally:
        settings.TENANT_ISOLATION_MODE = original_mode
