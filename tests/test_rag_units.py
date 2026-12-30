import unittest
from unittest.mock import patch

from langchain_core.documents import Document

import app.services.ingest_service as ingest_module
from app.rag.chunks.chunker import chunker
from app.utils.organizer_retrieve import organizer_retrieve
from app.nodes.validate_context_node import (
    ContextValidation,
    _apply_validation_result,
    _build_local_validation,
    _parse_validation_response,
)
from app.graphs.rag_graph import route_after_validate
from app.nodes.rerank_node import rerank_node


class RagUnitsTest(unittest.TestCase):
    def test_chunker_keeps_source_page_and_adds_chunk_id(self) -> None:
        chunks = chunker(
            [
                Document(
                    page_content="Texto simples para chunk.",
                    metadata={"source": "arquivo.pdf", "page": 2},
                )
            ]
        )

        self.assertEqual(len(chunks), 1)
        self.assertEqual(chunks[0].metadata["source"], "arquivo.pdf")
        self.assertEqual(chunks[0].metadata["page"], 2)
        self.assertTrue(chunks[0].metadata["chunk_id"])

    def test_organizer_retrieve_accepts_scored_documents(self) -> None:
        doc = Document(
            page_content="Contexto",
            metadata={"source": "arquivo.pdf", "chunk_id": "chunk-1"},
        )

        result = organizer_retrieve([(doc, 0.91)])

        self.assertEqual(result["context"], ["Contexto"])
        self.assertEqual(result["sources"], ["arquivo.pdf"])
        self.assertEqual(result["chunk_id"], ["chunk-1"])
        self.assertEqual(result["retrieval_score"], [0.91])

    def test_reranking_keeps_source_ids_and_scores_with_surviving_passages(self) -> None:
        state = {
            "question": "Qual é o prazo?",
            "context": ["A", "B", "C"],
            "sources": ["a.pdf", "b.pdf", "c.pdf"],
            "chunk_id": ["a1", "b1", "c1"],
            "retrieval_score": [0.9, 0.8, 0.7],
        }
        with patch("app.nodes.rerank_node.score_query_passage_pairs", return_value=[0.2, -1, 0.6]):
            result = rerank_node(state)
        self.assertEqual(result["reranked_context"], ["C", "A"])
        self.assertEqual(result["sources"], ["c.pdf", "a.pdf"])
        self.assertEqual(result["chunk_id"], ["c1", "a1"])
        self.assertEqual(result["retrieval_score"], [0.7, 0.9])
        self.assertEqual(result["reranked_score"], [0.6, 0.2])

    def test_ingest_service_indexes_normalized_documents(self) -> None:
        indexed_documents = None

        def fake_normalize_pdf(file_path: str, source_name: str | None = None) -> list[Document]:
            return [
                Document(
                    page_content="Texto",
                    metadata={"source": source_name, "page": 0, "chunk_id": "chunk-1"},
                )
            ]

        def fake_get_vector_store(document: list[Document] | None = None):
            nonlocal indexed_documents
            indexed_documents = document
            return object()

        original_normalize_pdf = ingest_module.normalize_pdf
        original_get_vector_store = ingest_module.get_vector_store
        ingest_module.normalize_pdf = fake_normalize_pdf
        ingest_module.get_vector_store = fake_get_vector_store

        try:
            result = ingest_module.ingest_service("temp.pdf", source_name="arquivo.pdf")
        finally:
            ingest_module.normalize_pdf = original_normalize_pdf
            ingest_module.get_vector_store = original_get_vector_store

        self.assertEqual(result, {"document_source": "arquivo.pdf", "chunks_count": 1})
        self.assertEqual(indexed_documents[0].metadata["source"], "arquivo.pdf")

    def test_context_validation_requires_sufficient_confidence_and_evidence(self) -> None:
        state = {
            "question": "Monte questoes sobre direito constitucional",
            "context": ["Texto sobre direito constitucional."],
        }
        validation = ContextValidation(
            answerability="sufficient",
            confidence=0.9,
            reason="O contexto fala diretamente do tema.",
            evidence=["direito constitucional"],
        )

        result = _apply_validation_result(state, validation)

        self.assertTrue(result["valid_context"])
        self.assertEqual(result["validation_answerability"], "sufficient")
        self.assertEqual(result["validation_confidence"], 0.9)

    def test_context_validation_accepts_partial_usable_context(self) -> None:
        state = {
            "question": "Monte questoes sobre direito constitucional",
            "context": ["Texto generico."],
        }
        validation = ContextValidation(
            answerability="partial",
            confidence=0.8,
            reason="O contexto e relacionado, mas insuficiente.",
            evidence=["Texto generico"],
        )

        result = _apply_validation_result(state, validation)

        self.assertTrue(result["valid_context"])

    def test_context_validation_rejects_insufficient_context(self) -> None:
        state = {
            "question": "Monte questoes sobre direito constitucional",
            "context": ["Texto irrelevante."],
        }
        validation = ContextValidation(
            answerability="insufficient",
            confidence=0.9,
            reason="O contexto nao cobre o tema.",
            evidence=["Texto irrelevante"],
        )

        result = _apply_validation_result(state, validation)

        self.assertFalse(result["valid_context"])

    def test_parse_validation_response_accepts_json_code_fence(self) -> None:
        validation = _parse_validation_response(
            """```json
            {
              "answerability": "sufficient",
              "confidence": 0.72,
              "reason": "Ha evidencias diretas.",
              "evidence": ["trecho relevante"]
            }
            ```"""
        )

        self.assertEqual(validation.answerability, "sufficient")
        self.assertEqual(validation.confidence, 0.72)

    def test_route_after_validate_fallbacks_when_validation_rejects_context(self) -> None:
        state = {
            "question": "Crie um caderno de questoes sobre ossos",
            "context": ["Curiosidades sobre os ossos"],
            "valid_context": False,
        }

        self.assertEqual(route_after_validate(state), "fallback")

    def test_route_after_validate_continues_when_validation_approves_context(self) -> None:
        state = {
            "question": "Crie um caderno de questoes sobre ossos",
            "context": ["Curiosidades sobre os ossos"],
            "valid_context": True,
        }

        self.assertEqual(route_after_validate(state), "rerank")

    def test_route_after_validate_fallbacks_when_context_is_empty(self) -> None:
        state = {
            "question": "Crie um caderno de questoes sobre ossos",
            "context": [],
            "valid_context": False,
        }

        self.assertEqual(route_after_validate(state), "fallback")

    def test_local_validation_approves_question_generation_context(self) -> None:
        validation = _build_local_validation(
            question="Crie um caderno de questoes sobre ossos",
            context=[
                "Curiosidades sobre os ossos. Os bebes nascem com cerca de 300 ossos.",
                "Os ossos produzem sangue por meio da medula ossea.",
            ],
            retrieval_scores=[0.58, 0.54],
        )

        self.assertEqual(validation.answerability, "sufficient")
        self.assertGreaterEqual(validation.confidence, 0.65)
        self.assertTrue(validation.evidence)


if __name__ == "__main__":
    unittest.main()
