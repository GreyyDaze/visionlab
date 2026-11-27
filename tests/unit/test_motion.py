import tempfile
import unittest
from pathlib import Path

from visionlab.core.motion import build_motion_timeline, clarity_score

from tests.conftest import make_image, make_noise_image


class TestMotion(unittest.TestCase):
    def test_clarity(self):
        with tempfile.TemporaryDirectory() as tmp:
            flat = Path(tmp) / "flat.png"
            noise = Path(tmp) / "noise.png"
            make_image(flat, size=(256, 256))
            make_noise_image(noise)
            self.assertGreater(clarity_score(noise), clarity_score(flat))

    def test_timeline(self):
        with tempfile.TemporaryDirectory() as tmp:
            first = make_image(Path(tmp) / "a.png")
            second = make_image(Path(tmp) / "b.png")
            from PIL import Image
            image = Image.open(second)
            image.paste("red", (40, 10, 60, 30))
            image.save(second)
            self.assertTrue(any(
                "scene nearly unchanged" in line
                for line in build_motion_timeline([first, first])
            ))
            self.assertTrue(any(
                "pixels changed" in line
                for line in build_motion_timeline([first, second])
            ))


if __name__ == "__main__":
    unittest.main()
