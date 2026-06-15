import tempfile
import unittest
from pathlib import Path

from PIL import Image

from mcp_server import server


class ServerValidationTests(unittest.TestCase):
    def test_resolve_image_path_requires_absolute_path(self):
        with self.assertRaisesRegex(ValueError, "absolute"):
            server.resolve_image_path("relative.png")

    def test_resolve_image_path_requires_existing_file(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            missing = Path(tmpdir) / "missing.png"

            with self.assertRaisesRegex(FileNotFoundError, "Image file does not exist"):
                server.resolve_image_path(str(missing.resolve()))

    def test_resolve_image_path_rejects_directories(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            with self.assertRaisesRegex(ValueError, "not a file"):
                server.resolve_image_path(str(Path(tmpdir).resolve()))

    def test_load_rgb_image_converts_valid_image(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            image_path = Path(tmpdir) / "sample.png"
            Image.new("RGBA", (2, 2), (255, 0, 0, 128)).save(image_path)

            image = server.load_rgb_image(str(image_path.resolve()))

            self.assertEqual(image.mode, "RGB")
            self.assertEqual(image.size, (2, 2))

    def test_load_rgb_image_reports_invalid_image(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            image_path = Path(tmpdir) / "broken.png"
            image_path.write_text("not an image", encoding="utf-8")

            with self.assertRaisesRegex(ValueError, "Could not open image"):
                server.load_rgb_image(str(image_path.resolve()))


if __name__ == "__main__":
    unittest.main()
