"""Optional OpenTelemetry spans. Attributes hold counts, scores and outcomes, never document or user text."""

from collections.abc import Callable
from contextlib import contextmanager
from functools import wraps
from pathlib import Path

from opentelemetry import trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter, SimpleSpanProcessor

from app.core.settings import settings


def _tracer() -> trace.Tracer:
    if not settings.TRACE_FILE and not settings.TRACE_OTLP_ENDPOINT:
        return trace.NoOpTracer()
    provider = TracerProvider(resource=Resource.create({"service.name": "questrag"}))
    if settings.TRACE_FILE:
        path = Path(settings.TRACE_FILE)
        path.parent.mkdir(parents=True, exist_ok=True)
        exporter = ConsoleSpanExporter(
            out=path.open("a", encoding="utf-8"), formatter=lambda span: span.to_json(indent=None) + "\n"
        )
        provider.add_span_processor(SimpleSpanProcessor(exporter))
    if settings.TRACE_OTLP_ENDPOINT:
        from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter

        provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter(endpoint=settings.TRACE_OTLP_ENDPOINT)))
    return provider.get_tracer("questrag")


tracer = _tracer()


@contextmanager
def span(name: str, **attributes):
    # Exception messages can quote document text, so record only their type.
    with tracer.start_as_current_span(
        name, attributes=attributes, record_exception=False, set_status_on_exception=False
    ) as current:
        try:
            yield current
        except Exception as exc:
            current.set_attribute("error.type", type(exc).__name__)
            current.set_status(trace.StatusCode.ERROR)
            raise


def traced_node(name: str, node: Callable[[dict], dict]) -> Callable[[dict], dict]:
    @wraps(node)
    def run(state):
        with span(f"rag.{name}") as current:
            result = node(state)
            current.set_attribute("rag.attempt", result.get("retrieval_attempts") or 0)
            current.set_attribute("rag.passages", len(result.get("reranked_context") or result.get("context") or []))
            for key in ("valid_context", "validation_confidence"):
                if result.get(key) is not None:
                    current.set_attribute(f"rag.{key}", result[key])
            for key in ("retrieval_score", "reranked_score"):
                if result.get(key):
                    current.set_attribute(f"rag.max_{key}", max(result[key]))
            return result

    return run
