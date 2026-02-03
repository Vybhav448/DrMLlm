from app.serving.deployment_manager import DeploymentManager


class StubBackend:
    def __init__(self):
        self.called = False

    def forward_chat(self, payload):
        self.called = True
        return {"ok": True, "payload": payload}

    def forward_completion(self, payload):
        self.called = True
        return {"ok": True, "payload": payload}


def test_forward_chat_uses_vllm_backend():
    manager = DeploymentManager()
    stub = StubBackend()
    manager.vllm_backend = stub
    resp = manager.forward_chat("vllm", {"model": "x"})
    assert stub.called is True
    assert resp["ok"] is True


def test_forward_completion_uses_vllm_backend():
    manager = DeploymentManager()
    stub = StubBackend()
    manager.vllm_backend = stub
    resp = manager.forward_completion("vllm", {"model": "x"})
    assert stub.called is True
    assert resp["ok"] is True
