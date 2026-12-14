"""Оптимизация картинок, загруженных через админку: JPEG/PNG -> WebP.

Правила:
- SVG, WebP, GIF, AVIF не трогаем (векторные, уже сжатые, анимация).
- JPEG -> lossy WebP, качество 85 (визуально неотличимо, обычно -30..60% размера).
- PNG с прозрачностью и логотипы -> lossless WebP (края и текст остаются чёткими).
- PNG без прозрачности -> lossless; если lossless получился больше исходника, то lossy 85.
- Сторона больше UPLOAD_IMAGE_MAX_SIDE (по умолчанию 2560 px) уменьшается с сохранением пропорций.
- Если результат не меньше исходника и ничего не уменьшали, остаётся исходный файл.
- EXIF-поворот применяется, метаданные (GPS и т.п.) не сохраняются; ICC-профиль сохраняется.
"""

from __future__ import annotations

import io
import os
from dataclasses import dataclass

from django.conf import settings
from PIL import Image, ImageOps

CONVERTIBLE = {".jpg", ".jpeg", ".png"}
LOSSY_QUALITY = 85
DEFAULT_MAX_SIDE = 2560


@dataclass
class Result:
    name: str
    data: bytes
    changed: bool
    mode: str  # "lossy" | "lossless" | "kept"


def max_side() -> int:
    return int(getattr(settings, "UPLOAD_IMAGE_MAX_SIDE", DEFAULT_MAX_SIDE))


def _encode(img: Image.Image, *, lossless: bool, icc) -> bytes:
    buf = io.BytesIO()
    kw = {"format": "WEBP", "method": 6}
    if icc:
        kw["icc_profile"] = icc
    if lossless:
        kw["lossless"] = True
    else:
        kw["quality"] = LOSSY_QUALITY
    img.save(buf, **kw)
    return buf.getvalue()


def optimize_image(name: str, raw: bytes, *, prefer_lossless: bool = False) -> Result:
    """Вернуть (новое имя, байты). При любой ошибке возвращает исходник."""
    base, ext = os.path.splitext(name)
    ext = ext.lower()
    kept = Result(name, raw, False, "kept")
    if ext not in CONVERTIBLE:
        return kept
    try:
        img = Image.open(io.BytesIO(raw))
        img.load()
        if getattr(img, "is_animated", False):
            return kept
        icc = img.info.get("icc_profile")
        img = ImageOps.exif_transpose(img)
        has_alpha = img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info)
        img = img.convert("RGBA" if has_alpha else "RGB")
        resized = False
        limit = max_side()
        if max(img.size) > limit:
            img.thumbnail((limit, limit), Image.LANCZOS)
            resized = True
        if ext == ".png":
            data = _encode(img, lossless=True, icc=icc)
            mode = "lossless"
            if not (has_alpha or prefer_lossless) and len(data) > len(raw):
                data, mode = _encode(img, lossless=False, icc=icc), "lossy"
        else:
            # JPEG уже «с потерями»: lossless WebP из него не меньше, а только раздувает файл
            data, mode = _encode(img, lossless=False, icc=icc), "lossy"
    except Exception:  # битый/необычный файл: пусть остаётся как есть, валидацию делает форма
        return kept
    if len(data) >= len(raw) and not resized:
        return kept
    return Result(base + ".webp", data, True, mode)
