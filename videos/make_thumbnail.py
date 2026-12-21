#!/usr/bin/env python3
"""Composes a YouTube thumbnail (1280x720) from background art + bold type.

Usage:
  python3 videos/make_thumbnail.py --background art.png \
      --out videos/weekly/2026-year-review/thumbnail-youtube.png \
      [--title AIRSHIPS] [--year 2026] [--subtitle "the year in review"]

The background is cover-cropped, a left-hand gradient keeps the type legible,
and every line is drawn with a dark outline and a soft shadow.
"""

import argparse

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1280, 720
FONT_BLACK = '/usr/share/fonts/truetype/lato/Lato-Black.ttf'
FONT_SEMI = '/usr/share/fonts/truetype/lato/Lato-Semibold.ttf'
INK = (8, 17, 28)
WHITE = (242, 247, 251)
ACCENT = (76, 201, 240)


def cover(image, size):
    target_w, target_h = size
    scale = max(target_w / image.width, target_h / image.height)
    resized = image.resize(
        (max(1, round(image.width * scale)), max(1, round(image.height * scale))),
        Image.LANCZOS,
    )
    left = (resized.width - target_w) // 2
    top = (resized.height - target_h) // 2
    return resized.crop((left, top, left + target_w, top + target_h))


def left_gradient(size, strength=215):
    width, height = size
    column = Image.new('L', (width, 1))
    pixels = column.load()
    fade_end = int(width * 0.62)
    for x in range(width):
        if x < fade_end:
            t = x / fade_end
            pixels[x, 0] = int(strength * (1 - t) ** 1.4)
        else:
            pixels[x, 0] = 0
    return column.resize((width, height))


def text_with_shadow(base, xy, text, font, fill, stroke_width=6, stroke=INK):
    shadow = Image.new('RGBA', base.size, (0, 0, 0, 0))
    shadow_draw = ImageDraw.Draw(shadow)
    shadow_draw.text(
        (xy[0] + 5, xy[1] + 6), text, font=font, fill=(0, 0, 0, 200),
        stroke_width=stroke_width, stroke_fill=(0, 0, 0, 200),
    )
    shadow = shadow.filter(ImageFilter.GaussianBlur(6))
    base.alpha_composite(shadow)
    draw = ImageDraw.Draw(base)
    draw.text(xy, text, font=font, fill=fill, stroke_width=stroke_width, stroke_fill=stroke)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--background', required=True)
    parser.add_argument('--out', required=True)
    parser.add_argument('--title', default='AIRSHIPS')
    parser.add_argument('--year', default='2026')
    parser.add_argument('--subtitle', default='the year in review')
    parser.add_argument('--brand', default='OpenAirship')
    parser.add_argument('--zoom', type=float, default=1.0)
    parser.add_argument('--focus-x', type=float, default=0.5)
    parser.add_argument('--focus-y', type=float, default=0.5)
    args = parser.parse_args()

    background = Image.open(args.background).convert('RGB')
    canvas = cover(background, (W, H)).convert('RGBA')
    if args.zoom > 1.0:
        crop_w, crop_h = int(W / args.zoom), int(H / args.zoom)
        left = int(args.focus_x * (W - crop_w))
        top = int(args.focus_y * (H - crop_h))
        canvas = canvas.crop((left, top, left + crop_w, top + crop_h)).resize(
            (W, H), Image.LANCZOS
        )

    shade = Image.new('RGB', (W, H), INK)
    canvas = Image.composite(
        Image.blend(canvas.convert('RGB'), shade, 0.45).convert('RGBA'),
        canvas,
        left_gradient((W, H)),
    )

    title_font = ImageFont.truetype(FONT_BLACK, 128)
    year_font = ImageFont.truetype(FONT_BLACK, 210)
    sub_font = ImageFont.truetype(FONT_SEMI, 52)
    brand_font = ImageFont.truetype(FONT_SEMI, 34)

    x = 64
    text_with_shadow(canvas, (x, 120), args.title, title_font, WHITE, stroke_width=7)
    text_with_shadow(canvas, (x - 6, 236), args.year, year_font, ACCENT, stroke_width=9)
    text_with_shadow(canvas, (x + 4, 486), args.subtitle, sub_font, WHITE, stroke_width=4)

    draw = ImageDraw.Draw(canvas)
    draw.rectangle([x, 596, x + 10, 640], fill=ACCENT)
    draw.text((x + 26, 600), f'{args.brand}  ·  year review special', font=brand_font,
              fill=WHITE)

    canvas.convert('RGB').save(args.out, quality=95)
    print(f'wrote {args.out} ({W}x{H})')


if __name__ == '__main__':
    main()
