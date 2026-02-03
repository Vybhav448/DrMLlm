"""Prometheus metrics and helpers"""
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
from typing import Optional

REQUEST_COUNT = Counter(
    "drmlm_requests_total",
    "Total HTTP requests",
    ["tenant_id", "path", "method", "status"],
)

REQUEST_LATENCY = Histogram(
    "drmlm_request_latency_seconds",
    "Request latency in seconds",
    ["tenant_id", "path", "method"],
)

TOKENS_USED = Counter(
    "drmlm_tokens_used_total",
    "Total tokens used by inference",
    ["tenant_id", "deployment_id"],
)


def record_request(tenant_id: str, path: str, method: str, status: str, latency: float) -> None:
    REQUEST_COUNT.labels(tenant_id, path, method, status).inc()
    REQUEST_LATENCY.labels(tenant_id, path, method).observe(latency)


def record_tokens(tenant_id: str, deployment_id: str, total_tokens: int) -> None:
    if total_tokens is not None:
        TOKENS_USED.labels(tenant_id, deployment_id).inc(total_tokens)


def metrics_response():
    data = generate_latest()
    return data, CONTENT_TYPE_LATEST
