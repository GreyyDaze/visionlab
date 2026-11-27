import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from visionlab.core.errors import ValidationError
from visionlab.core.security import (
    retry_call,
    sanitize_text,
    thumbnail_url,
    validate_directory,
    validate_file,
    validate_media_path,
)

from tests.conftest import make_image


class TestSecurity(unittest.TestCase):
    def test_sanitize_text(self):
        self.assertEqual(sanitize_text("  a\x00b\n c  "), "a b c")
        self.assertEqual(len(sanitize_text("x" * 100, max_chars=10)), 10)

    def test_media_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "note.exe"
            bad.write_bytes(b"x")
            with self.assertRaises(ValidationError):
                validate_media_path(bad)
            with self.assertRaises(ValidationError):
                validate_media_path(Path(tmp) / "missing.png")
            self.assertEqual(validate_media_path(make_image(Path(tmp) / "ok.png")),
                             (Path(tmp) / "ok.png").resolve())

    def test_directory_and_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(validate_directory(tmp), Path(tmp).resolve())
            with self.assertRaises(ValidationError):
                validate_directory(Path(tmp) / "missing")
            checkpoint = Path(tmp) / "g.pt"
            checkpoint.write_bytes(b"x")
            self.assertEqual(validate_file(checkpoint, {".pt"}), checkpoint.resolve())
            with self.assertRaises(ValidationError):
                validate_file(checkpoint, {".png"})

    def test_retry_call(self):
        attempts = []

        def flaky():
            attempts.append(1)
            if len(attempts) < 3:
                raise OSError("transient")
            return "ok"

        with patch("visionlab.core.security.time.sleep"):
            self.assertEqual(retry_call(flaky, attempts=3), "ok")
        self.assertEqual(len(attempts), 3)

        with patch("visionlab.core.security.time.sleep"):
            with self.assertRaises(OSError):
                retry_call(lambda: (_ for _ in ()).throw(OSError("always")), attempts=2)

    def test_thumbnail_url(self):
        with self.assertRaises(ValidationError):
            thumbnail_url("bad/../../id")
        self.assertTrue(thumbnail_url("aK8HV27hLIo").startswith("https://i.ytimg.com/"))


if __name__ == "__main__":
    unittest.main()
