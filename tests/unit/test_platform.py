import os
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from visionlab.server.api import app
from visionlab.server.db import Base
from visionlab.server.rag import embed_text, embedding_dim, vector_literal


class TestRAG(unittest.TestCase):
    def test_embedding(self):
        with patch.dict(os.environ, {"VISIONLAB_EMBEDDINGS": "hash"}):
            first = embed_text("premium ceramic mug")
            second = embed_text("premium ceramic mug")
            self.assertEqual(len(first), embedding_dim())
        self.assertEqual(first, second)
        literal = vector_literal(first)
        self.assertTrue(literal.startswith("["))
        self.assertTrue(literal.endswith("]"))


class TestSettings(unittest.TestCase):
    def test_env_strips_quotes(self):
        from visionlab.server.settings import _env
        with patch.dict(os.environ, {"VISIONLAB_TEST_VALUE": '"https://example.com"'}):
            self.assertEqual(_env("VISIONLAB_TEST_VALUE"), "https://example.com")


class TestDatabase(unittest.TestCase):
    def test_tables(self):
        expected = {"jobs", "job_steps", "assets", "concepts",
                    "memory_cases", "audit"}
        self.assertEqual(set(Base.metadata.tables), expected)


class TestAPI(unittest.TestCase):
    def test_cors_preflight(self):
        with TestClient(app) as client:
            response = client.options(
                "/jobs",
                headers={
                    "Origin": "http://localhost:5173",
                    "Access-Control-Request-Method": "GET",
                },
            )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers.get("access-control-allow-origin"), "*")

    def test_health(self):
        with TestClient(app) as client:
            response = client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})


if __name__ == "__main__":
    unittest.main()
