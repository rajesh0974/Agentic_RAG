"""Quality and safety checks for RAG retrieval and citation handling."""
import atexit
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.auth.dependencies import get_current_user
from app.core.config import settings
from app.core.database import SessionLocal, engine
from app.main import app
from app.rag.pipeline import ABSTENTION, answer_question, get_embedding_model, retrieve_chunks, validate_citations

atexit.register(engine.dispose)


class CitationValidationTests(unittest.TestCase):
    def setUp(self):
        self.chunks = [
            {"id": 41, "source": "regulations.pdf", "page": 12, "similarity": 0.71, "text": "Evidence"},
            {"id": 42, "source": "regulations.pdf", "page": 13, "similarity": 0.63, "text": "More evidence"},
        ]

    def test_valid_markers_resolve_to_retrieved_pages(self):
        answer, citations = validate_citations("Attendance is required [1].", self.chunks)
        self.assertEqual(answer, "Attendance is required [1].")
        self.assertEqual(citations[0]["source"], "regulations.pdf")
        self.assertEqual(citations[0]["page"], 12)
        self.assertEqual(citations[0]["chunk_id"], 41)

    def test_unknown_marker_fails_closed(self):
        answer, citations = validate_citations("Unsupported claim [3].", self.chunks)
        self.assertEqual(answer, ABSTENTION)
        self.assertEqual(citations, [])

    def test_uncited_claim_fails_closed(self):
        answer, citations = validate_citations("Attendance is required.", self.chunks)
        self.assertEqual(answer, ABSTENTION)
        self.assertEqual(citations, [])

    def test_uncited_abstention_is_preserved(self):
        answer, citations = validate_citations("I could not verify this from the passages.", self.chunks)
        self.assertIn("could not verify", answer)
        self.assertEqual(citations, [])


class DatabaseRetrievalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.model = get_embedding_model()

    def test_supported_question_has_above_threshold_matches(self):
        with SessionLocal() as db:
            matches = retrieve_chunks(db, "What are the minimum attendance requirements for students?", self.model)
        self.assertTrue(matches)
        self.assertTrue(all(match["similarity"] >= settings.RAG_MIN_SIMILARITY for match in matches))
        self.assertTrue(all(match["source"] and match["page"] > 0 for match in matches))

    def test_unrelated_question_abstains_without_calling_llm(self):
        with SessionLocal() as db, patch("app.rag.pipeline.generate_rag_response") as generate:
            result = answer_question(db, "What is the refund policy for hostel fees?", model=self.model)
        self.assertEqual(result["answer"], ABSTENTION)
        self.assertEqual(result["citations"], [])
        self.assertEqual(result["retrieved_count"], 0)
        generate.assert_not_called()


class RagAuthenticationTests(unittest.TestCase):
    def test_ask_endpoint_requires_authentication(self):
        with TestClient(app) as client:
            response = client.post("/rag/ask", json={"question": "Minimum attendance requirements?"})
        self.assertEqual(response.status_code, 401)

    def test_document_ingestion_requires_admin_authentication(self):
        with TestClient(app) as client:
            response = client.post("/rag/admin/documents", files={"files": ("test.pdf", b"pdf", "application/pdf")})
        self.assertEqual(response.status_code, 401)

    def test_authenticated_unsupported_question_returns_safe_abstention(self):
        app.dependency_overrides[get_current_user] = lambda: SimpleNamespace(
            role="admin", department="CSE", college="Campus-IQ College"
        )
        try:
            with TestClient(app) as client:
                response = client.post("/rag/ask", json={"question": "What is the refund policy for hostel fees?"})
        finally:
            app.dependency_overrides.pop(get_current_user, None)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["citations"], [])
        self.assertEqual(response.json()["retrieved_count"], 0)
        self.assertIn("could not verify", response.json()["answer"].lower())


if __name__ == "__main__":
    unittest.main()
