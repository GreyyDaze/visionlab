import json
import tempfile
import unittest
from pathlib import Path

from visionlab.core.config import MODEL_REGISTRY, model_spec
from visionlab.core.errors import ValidationError
from visionlab.pipelines.chains import CHAINS, _load_state, _save_state, run_chain


class TestModelRegistry(unittest.TestCase):
    def test_spec(self):
        self.assertEqual(model_spec("pixart")["loader"], "pixart")
        self.assertEqual(model_spec("sdxl-lcm")["loader"], "sdxl")
        self.assertEqual(model_spec("sdxl-turbo")["loader"], "sdxl-turbo")
        self.assertEqual(model_spec("animate-sd15")["kind"], "video")
        self.assertIn("sdxl-turbo", MODEL_REGISTRY)

    def test_unknown_model(self):
        with self.assertRaises(KeyError):
            model_spec("missing")


class TestChains(unittest.TestCase):
    def test_recipes(self):
        for name in ("image-only", "image-polish", "simple-reel",
                     "concept-copy", "quality-polish", "best-concept", "motion-reel"):
            self.assertTrue(CHAINS[name])

    def test_state_round_trip(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "state.json"
            state = {"goal": "a", "completed": {"0": {"image": "x.png"}}}
            _save_state(path, state)
            self.assertEqual(json.loads(path.read_text()), state)
            self.assertEqual(_load_state(path, "a"), state)
            self.assertEqual(_load_state(path, "b"), {"goal": "b", "completed": {}})

    def test_unknown_chain(self):
        with self.assertRaises(ValidationError):
            run_chain("missing", "goal")


if __name__ == "__main__":
    unittest.main()
