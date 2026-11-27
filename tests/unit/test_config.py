import tempfile
import unittest
from pathlib import Path

from visionlab.core.config import LOCAL_MODEL_REPOS, resolve_model
from visionlab.core.errors import ValidationError
from visionlab.pipelines.fetch import fetch_models


class TestModelResolution(unittest.TestCase):
    def test_falls_back_to_repo_id(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(
                resolve_model("pixart", model_dir=Path(tmp)),
                LOCAL_MODEL_REPOS["pixart"],
            )

    def test_prefers_local_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            local = Path(tmp) / "pixart"
            local.mkdir()
            self.assertEqual(resolve_model("pixart", model_dir=Path(tmp)), str(local))

    def test_explicit_repo_id(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(
                resolve_model("custom", "org/name", Path(tmp)), "org/name"
            )

    def test_qwen_critic_available(self):
        self.assertIn("qwen", LOCAL_MODEL_REPOS)
        self.assertTrue(LOCAL_MODEL_REPOS["qwen"].startswith("Qwen/"))

    def test_fetch_rejects_unknown_model(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValidationError):
                fetch_models(["unknown"], model_dir=Path(tmp))


if __name__ == "__main__":
    unittest.main()
