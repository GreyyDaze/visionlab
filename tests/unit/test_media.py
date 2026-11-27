import tempfile
import unittest
from pathlib import Path

from PIL import Image

from visionlab.core.errors import ValidationError
from visionlab.core.media import _zoompan_filter, atomic_save_image



class TestMedia(unittest.TestCase):
    def test_zoompan_filter(self):
        with self.assertRaises(ValidationError):
            _zoompan_filter("spin", 30, 0.1, 30, (1080, 1920))
        self.assertIn("zoompan", _zoompan_filter("pan-right", 30, 0.1, 30, (1080, 1920)))
        self.assertIn("zoompan", _zoompan_filter("zoom-out", 30, 0.1, 30, (1080, 1920)))

    def test_atomic_save(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "nested" / "out.png"
            atomic_save_image(Image.new("RGB", (4, 4), "red"), target)
            with Image.open(target) as saved:
                self.assertEqual(saved.size, (4, 4))

    def test_validate_before_make_clip(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.txt"
            bad.write_bytes(b"not media")
            from visionlab.core.security import validate_media_path
            with self.assertRaises(ValidationError):
                validate_media_path(bad)


if __name__ == "__main__":
    unittest.main()
