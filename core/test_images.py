"""Конвертация загрузок JPEG/PNG в WebP (core/imaging.py, core/fields.py, команда optimize_images)."""

import shutil
import tempfile
from io import BytesIO, StringIO
from pathlib import Path

from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import SimpleTestCase, TestCase, override_settings
from PIL import Image

from core.imaging import optimize_image
from core.models import University


def make(fmt, size=(300, 200), mode="RGB", color=(200, 30, 30)):
    img = Image.new(mode, size, color)
    for x in range(0, size[0], 7):  # немного «шума», чтобы файл не был пустым
        img.putpixel((x, x % size[1]), (0, 0, 0, 255) if mode == "RGBA" else (0, 0, 0))
    buf = BytesIO()
    img.save(buf, fmt)
    return buf.getvalue()


class OptimizeImageTests(SimpleTestCase):
    def test_jpeg_becomes_lossy_webp(self):
        r = optimize_image("Photo.JPG", make("JPEG", (1200, 900)))
        self.assertTrue(r.changed)
        self.assertEqual((r.name, r.mode), ("Photo.webp", "lossy"))
        self.assertEqual(Image.open(BytesIO(r.data)).format, "WEBP")

    def test_png_with_alpha_is_lossless_and_keeps_transparency(self):
        raw = make("PNG", (400, 300), "RGBA", (10, 20, 200, 0))
        r = optimize_image("logo.png", raw)
        out = Image.open(BytesIO(r.data))
        self.assertEqual(r.mode, "lossless")
        self.assertEqual(out.mode, "RGBA")
        self.assertEqual(out.getpixel((399, 299))[3], 0)

    def test_untouched_formats(self):
        for name in ("a.svg", "a.webp", "a.gif", "a.avif", "a.pdf"):
            r = optimize_image(name, b"data")
            self.assertEqual((r.name, r.data, r.changed), (name, b"data", False))

    def test_broken_file_is_kept(self):
        self.assertFalse(optimize_image("x.png", b"not an image").changed)

    @override_settings(UPLOAD_IMAGE_MAX_SIDE=500)
    def test_large_image_is_downscaled(self):
        r = optimize_image("big.png", make("PNG", (1500, 1000)))
        self.assertEqual(Image.open(BytesIO(r.data)).size, (500, 333))

    def test_not_larger_than_original(self):
        raw = make("PNG", (40, 40))
        r = optimize_image("tiny.png", raw)
        self.assertLessEqual(len(r.data), len(raw))


class UploadFieldTests(TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        override = override_settings(MEDIA_ROOT=self.tmp)
        override.enable()
        self.addCleanup(override.disable)

    def test_upload_is_saved_as_webp(self):
        u = University.objects.create(name="A", location="X")
        u.logo.save("brand.jpg", SimpleUploadedFile("brand.jpg", make("JPEG", (800, 600))), save=True)
        u.refresh_from_db()
        self.assertEqual(u.logo.name, "universities/logos/brand.webp")
        self.assertEqual(Image.open(u.logo.path).format, "WEBP")
        self.assertTrue(u.logo.url.endswith("/media/universities/logos/brand.webp"))

    def test_svg_is_not_touched(self):
        u = University.objects.create(name="B", location="X")
        u.logo.save("v.svg", SimpleUploadedFile("v.svg", b"<svg/>"), save=True)
        self.assertEqual(u.logo.name, "universities/logos/v.svg")
        self.assertEqual(Path(u.logo.path).read_bytes(), b"<svg/>")

    def test_resaving_does_not_reconvert(self):
        u = University.objects.create(name="C", location="X")
        u.logo.save("p.png", SimpleUploadedFile("p.png", make("PNG")), save=True)
        name = u.logo.name
        u.save()
        self.assertEqual(u.logo.name, name)


class OptimizeCommandTests(TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        override = override_settings(MEDIA_ROOT=self.tmp)
        override.enable()
        self.addCleanup(override.disable)
        d = Path(self.tmp, "universities/logos")
        d.mkdir(parents=True)
        (d / "old.jpg").write_bytes(make("JPEG", (1200, 900)))
        self.u = University.objects.create(name="D", location="X", logo="universities/logos/old.jpg")

    def run_cmd(self, *args):
        out = StringIO()
        call_command("optimize_images", *args, stdout=out)
        return out.getvalue()

    def test_dry_run_changes_nothing(self):
        out = self.run_cmd("--dry-run")
        self.assertIn("old.jpg", out)
        self.u.refresh_from_db()
        self.assertEqual(self.u.logo.name, "universities/logos/old.jpg")
        self.assertFalse(Path(self.tmp, "universities/logos/old.webp").exists())

    def test_convert_keeps_old_file_by_default(self):
        self.run_cmd()
        self.u.refresh_from_db()
        self.assertEqual(self.u.logo.name, "universities/logos/old.webp")
        self.assertTrue(Path(self.tmp, "universities/logos/old.jpg").exists())

    def test_delete_old(self):
        self.run_cmd("--delete-old")
        self.assertFalse(Path(self.tmp, "universities/logos/old.jpg").exists())
        self.run_cmd()  # повторный запуск ничего не ломает
