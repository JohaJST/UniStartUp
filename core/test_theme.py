"""Тема платформы: палитра (static/css/palette.css) и блок UG_THEME в base.html."""
import re
from pathlib import Path

from django.test import TestCase

ROOT = Path(__file__).resolve().parent.parent
PALETTE = (ROOT / "static/css/palette.css").read_text(encoding="utf-8")
DEFINED = set(re.findall(r"(--k[134n]-[0-9a-f]{6})\s*:", PALETTE)) | {"--on1"}


def _sources():
    for sub, pattern in (("static/css", "*.css"), ("static/js", "*.js"), ("templates", "**/*.html")):
        for f in (ROOT / sub).glob(pattern):
            if f.name in ("prep-landing.css", "palette.css") or "vendor" in f.parts:
                continue
            yield f


class ThemeTests(TestCase):
    def test_every_used_token_is_defined(self):
        """Любой var(--k…-xxxxxx) в CSS/шаблонах/JS должен быть определён в palette.css."""
        missing = {}
        for f in _sources():
            text = f.read_text(encoding="utf-8")
            for token in set(re.findall(r"var\((--(?:k[134n]-[0-9a-f]{6}|on1))\)", text)):
                if token not in DEFINED:
                    missing.setdefault(token, []).append(f.name)
        self.assertFalse(missing, f"токены не определены в palette.css: {missing}")

    def test_prep_landing_is_independent(self):
        """prep-landing.css живёт на своей палитре и не использует токены темы."""
        text = (ROOT / "static/css/prep-landing.css").read_text(encoding="utf-8")
        self.assertNotIn("var(--k", text)
        self.assertNotIn("var(--on1", text)

    def test_base_has_theme_block_with_nonce(self):
        html = self.client.get("/uz/").content.decode()
        self.assertIn("window.UG_THEME", html)
        self.assertRegex(html, r'<script nonce="[^"]+">\s*window\.UG_THEME')
        self.assertIn("css/palette.css", html)
        self.assertIn("js/theme.js", html)
        for key in ("color1", "color2", "color3", "color4", "shrift"):
            self.assertIn(key, html)

    def test_defaults_in_base_match_theme_js(self):
        """Значения по умолчанию в base.html и в theme.js совпадают (иначе «по умолчанию» уже не default)."""
        html = (ROOT / "templates/base.html").read_text(encoding="utf-8")
        js = (ROOT / "static/js/theme.js").read_text(encoding="utf-8")
        for mode in ("light", "dark"):
            pat = rf"{mode}:\s*\{{\s*color1:\s*'(#\w+)',\s*color2:\s*'(#\w+)',\s*color3:\s*'(#\w+)',\s*color4:\s*'(#\w+)'"
            self.assertEqual(re.search(pat, html).groups(), re.search(pat, js).groups(), mode)
