import unittest
from unittest.mock import patch

from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

from app.core import telemetry


class TelemetryTest(unittest.TestCase):
    def test_spans_keep_measurements_and_omit_text(self):
        exporter = InMemorySpanExporter()
        provider = TracerProvider()
        provider.add_span_processor(SimpleSpanProcessor(exporter))
        state = {"question": "secret question", "context": ["secret passage"], "retrieval_attempts": 2, "retrieval_score": [0.4, 0.7]}

        def fail(_):
            raise ValueError("secret failure")

        with patch.object(telemetry, "tracer", provider.get_tracer("test")):
            telemetry.traced_node("retrieve", lambda value: value)(state)
            with self.assertRaises(ValueError):
                telemetry.traced_node("generate", fail)(state)
        retrieved, failed = exporter.get_finished_spans()
        self.assertEqual(
            dict(retrieved.attributes), {"rag.attempt": 2, "rag.passages": 1, "rag.max_retrieval_score": 0.7}
        )
        self.assertEqual(failed.attributes["error.type"], "ValueError")
        self.assertFalse(failed.status.is_ok)
        self.assertNotIn("secret", retrieved.to_json() + failed.to_json())
