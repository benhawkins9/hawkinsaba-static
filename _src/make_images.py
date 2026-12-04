#!/usr/bin/env python3
"""Make the site's processed images. Run from the site folder:

    python3 _src/make_images.py

Updates the social share image and Apple touch icon from the current branding.
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

SRC = Path(__file__).resolve().parent
ROOT = SRC.parent
IMG = ROOT / "images"
ORIG = SRC / "originals"
FONTS = SRC / "fonts"


def share_image():
    W, H, M = 1200, 630, 80
    ivory, blue = (248, 245, 237), (25, 55, 70)
    muted, rainwater = (78, 98, 105), (82, 120, 135)
    img = Image.new("RGB", (W, H), ivory)
    draw = ImageDraw.Draw(img)

    photo_size = 400
    photo_x = W - M - photo_size
    photo = Image.open(IMG / "jessie-hawkins.webp").convert("RGB")
    photo = photo.resize((photo_size, photo_size), Image.LANCZOS)
    mask = Image.new("L", (photo_size, photo_size), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        [0, 0, photo_size - 1, photo_size - 1], radius=28, fill=255)
    img.paste(photo, (photo_x, (H - photo_size) // 2), mask)

    logo = Image.open(ORIG / "hawkins-wordmark.png").convert("RGBA")
    logo = logo.crop(logo.getchannel("A").getbbox())
    lw = 380
    lh = round(logo.height * lw / logo.width)
    logo = logo.resize((lw, lh), Image.LANCZOS)
    top = 86
    img.paste(logo, (M, top), logo)

    serif = ImageFont.truetype(str(FONTS / "newsreader-36-400.ttf"), 66)
    semi = ImageFont.truetype(str(FONTS / "inter-600.ttf"), 27)
    reg = ImageFont.truetype(str(FONTS / "inter-500.ttf"), 25)
    y = top + lh + 46
    for line in ("ABA Therapy and", "Caregiver Training"):
        draw.text((M - 3, y), line, font=serif, fill=blue)
        y += 72
    y += 22
    draw.rectangle([M, y, M + 2, y + 66], fill=rainwater)
    who = "Jessie Pinkerton Hawkins"
    draw.text((M + 20, y + 2), who, font=semi, fill=blue)
    draw.text((M + 20, y + 40), "Ocean Springs, Mississippi", font=reg, fill=muted)

    right_edge = M + 20 + draw.textlength(who, font=semi)
    assert right_edge < photo_x - 24, f"text runs into the photo ({right_edge})"
    assert y + 66 < H - 40, "text block too tall"
    out = IMG / "og-share.jpg"
    img.save(out, "JPEG", quality=88, optimize=True, progressive=True)
    print(out.name, img.size, out.stat().st_size, "bytes; text ends at x =",
          round(right_edge), "photo starts at", photo_x)


def touch_icon():
    scale = 4
    size = 180
    icon = Image.new("RGB", (size * scale, size * scale), "#f8f5ed")
    draw = ImageDraw.Draw(icon)

    def box(x1, y1, x2, y2):
        return tuple(point * scale for point in (x1, y1, x2, y2))

    draw.rounded_rectangle(box(40, 31, 58, 149), radius=3 * scale, fill="#193746")
    draw.rounded_rectangle(box(122, 31, 140, 149), radius=3 * scale, fill="#193746")
    draw.line([(57 * scale, 104 * scale), (123 * scale, 76 * scale)], fill="#426b78", width=6 * scale)
    for x, y in ((71, 98), (90, 90), (109, 82)):
        draw.ellipse(box(x - 5, y - 5, x + 5, y + 5), fill="#426b78")
    icon.resize((size, size), Image.LANCZOS).save(ROOT / "apple-touch-icon.png", optimize=True)


if __name__ == "__main__":
    share_image()
    touch_icon()
