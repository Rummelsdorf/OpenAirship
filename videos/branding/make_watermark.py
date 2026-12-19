#!/usr/bin/env python3
"""Generate the OpenAirship video watermark: a capital A inside a capital O.

Writes a transparent 1200x1200 master and the 150x150 YouTube watermark
(well under 1 MB). Run: python3 videos/branding/make_watermark.py
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
S = 1200
RING_W = 84
RING_MARGIN = 70
WHITE = (255, 255, 255, 255)


def draw_mark(size: int) -> Image.Image:
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # outer O: a circle ring
    d.ellipse([RING_MARGIN, RING_MARGIN, size - RING_MARGIN, size - RING_MARGIN],
              outline=WHITE, width=RING_W)
    # inner A, fitted to the ring's inner diameter
    inner = size - 2 * (RING_MARGIN + RING_W)
    font_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    probe = ImageFont.truetype(font_path, 600)
    bbox = d.textbbox((0, 0), "A", font=probe)
    w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
    target_w, target_h = inner * 0.78, inner * 0.86
    scale = min(target_w / w, target_h / h)
    font = ImageFont.truetype(font_path, int(600 * scale))
    bbox = d.textbbox((0, 0), "A", font=font)
    w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
    d.text(((size - w) / 2 - bbox[0], (size - h) / 2 - bbox[1] + size * 0.005), "A", font=font, fill=WHITE)
    return im


master = draw_mark(S)
master.save(HERE / "openairship-watermark-master.png")
small = master.resize((150, 150), Image.LANCZOS)
small.save(HERE / "openairship-watermark-150.png", optimize=True)
print("wrote master 1200x1200 and 150x150 watermark")
