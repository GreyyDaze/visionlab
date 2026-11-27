import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tests.conftest import make_image


class TestCLI(unittest.TestCase):
    def test_help_lists_commands(self):
        result = subprocess.run(
            [sys.executable, "-m", "visionlab.cli", "--help"],
            capture_output=True, text=True, timeout=60,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        for command in ("discover", "evolve", "watch", "motion", "video", "gan-train"):
            self.assertIn(command, result.stdout)

    def test_video_command_produces_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            image = make_image(Path(tmp) / "input.png", "blue", (64, 64))
            out = Path(tmp) / "out.mp4"
            result = subprocess.run(
                [sys.executable, "-m", "visionlab.cli", "video",
                 "--image", str(image), "--out", str(out),
                 "--duration", "1", "--size", "240x426"],
                capture_output=True, text=True, timeout=180,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue(out.exists() and out.stat().st_size > 0)


@unittest.skipUnless(
    os.getenv("VISIONLAB_INTEGRATION") == "1",
    "set VISIONLAB_INTEGRATION=1 to run model-downloading tests",
)
class TestModelIntegration(unittest.TestCase):
    def test_vlm_answers_simple_question(self):
        from visionlab.core.vlm import ask, load_cached
        with tempfile.TemporaryDirectory() as tmp:
            from PIL import Image, ImageDraw
            path = Path(tmp) / "circle.png"
            image = Image.new("RGB", (128, 128), "blue")
            ImageDraw.Draw(image).ellipse((30, 30, 90, 90), fill="red")
            image.save(path)
            processor, model, device = load_cached()
            answer = ask(processor, model, device, path,
                         "What color is the circle?")
            self.assertIn("red", answer.lower())


if __name__ == "__main__":
    unittest.main()
