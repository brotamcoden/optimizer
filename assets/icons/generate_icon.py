"""Erzeugt das TWEAK / CONTROL App-Icon (orange "ϟ" auf dunklem Grund)."""
from __future__ import annotations

import os

from PIL import Image, ImageDraw, ImageFont


def build_icon(out_path: str) -> None:
    sizes = [16, 24, 32, 48, 64, 128, 256]
    images = []
    for size in sizes:
        img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        margin = max(1, size // 16)
        radius = size // 5
        d.rounded_rectangle(
            [margin, margin, size - margin, size - margin],
            radius=radius, fill=(14, 16, 19, 255))
        accent = (245, 158, 11, 255)
        # "ϟ"-Glyph zeichnen (fallback: Blitz aus Polygonen)
        try:
            font = ImageFont.truetype("seguisym.ttf", int(size * 0.62))
        except Exception:
            try:
                font = ImageFont.truetype("arial.ttf", int(size * 0.62))
                d.text((size / 2, size / 2), "T", font=font, fill=accent, anchor="mm")
                images.append(img)
                continue
            except Exception:
                font = ImageFont.load_default()
        try:
            d.text((size / 2, size / 2), "\u03df", font=font, fill=accent, anchor="mm")
        except Exception:
            # Blitz-Polygon als Fallback
            cx, cy = size / 2, size / 2
            w = size * 0.22
            h = size * 0.34
            d.polygon([
                (cx + w * 0.15, cy - h), (cx - w * 0.55, cy + h * 0.15),
                (cx - w * 0.05, cy + h * 0.15), (cx - w * 0.15, cy + h),
                (cx + w * 0.55, cy - h * 0.15), (cx + w * 0.05, cy - h * 0.15),
            ], fill=accent)
        images.append(img)

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    images[-1].save(out_path, format="ICO",
                    sizes=[(s, s) for s in sizes], append_images=images[:-1])
    print(f"[OK] Icon erstellt: {out_path}")


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    build_icon(os.path.join(here, "tweak_control.ico"))
