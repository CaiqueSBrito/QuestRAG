import unittest

from langchain_core.documents import Document

from evaluation.retrieval import gold_ids, rank


class RetrievalEvaluationTest(unittest.TestCase):
    def test_only_same_page_chunks_with_the_answer_count_including_overlap(self):
        chunks = [
            Document(page_content=text, metadata={"page": page, "chunk_id": name})
            for name, page, text in [
                ("other", 0, "prazo de dez dias"),
                ("topic", 1, "Qual é o prazo?"),
                ("left", 1, "Prazo de dez\ndias"),
                ("right", 1, "dez dias consecutivos"),
            ]
        ]
        gold = gold_ids(chunks, 2, "dez dias")
        self.assertEqual(gold, {"left", "right"})
        self.assertEqual(rank(["other", "topic", "right", "left"], gold), 3)
        self.assertIsNone(rank(["other", "topic"], gold))
        with self.assertRaises(ValueError):
            gold_ids(chunks, 2, "trinta dias")
