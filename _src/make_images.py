#!/usr/bin/env python3
"""Make the site's processed images. Run from the site folder:

    python3 _src/make_images.py

Updates the social share image and Apple touch icon from the current branding.
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from build import PORTRAIT

SRC = Path(__file__).resolve().parent
ROOT = SRC.parent
IMG = ROOT / "images"
ORIG = SRC / "originals"
FONTS = SRC / "fonts"


def share_image():
    W, H, M = 1200, 630, 80
    ivory, blue = (247, 244, 237), (25, 55, 70)
    muted, rainwater = (78, 98, 105), (77, 113, 128)
    img = Image.new("RGB", (W, H), ivory)
    draw = ImageDraw.Draw(img)

    photo_size = 400
    photo_x = W - M - photo_size
    photo = Image.open(IMG / PORTRAIT).convert("RGB")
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

    serif = ImageFont.truetype(str(FONTS / "newsreader-36-400.ttf"), 48)
    semi = ImageFont.truetype(str(FONTS / "inter-600.ttf"), 27)
    reg = ImageFont.truetype(str(FONTS / "inter-500.ttf"), 25)
    y = top + lh + 31
    title_lines = ("ABA Therapy", "School Behavior Support", "Youth Justice", "BCBA Fieldwork Supervision")
    assert max(draw.textlength(line, font=serif) for line in title_lines) < photo_x - M - 24
    for line in title_lines:
        draw.text((M - 3, y), line, font=serif, fill=blue)
        y += 52
    y += 22
    draw.rectangle([M, y, M + 2, y + 66], fill=rainwater)
    who = "Jessie Pinkerton Hawkins"
    draw.text((M + 20, y + 2), who, font=semi, fill=blue)
    draw.text((M + 20, y + 40), "M.Ed., BCBA, LBA", font=reg, fill=muted)

    right_edge = M + 20 + draw.textlength(who, font=semi)
    assert right_edge < photo_x - 24, f"text runs into the photo ({right_edge})"
    assert y + 66 < H - 40, "text block too tall"
    out = IMG / "og-share.jpg"
    img.save(out, "JPEG", quality=88, optimize=True, progressive=True)
    print(out.name, img.size, out.stat().st_size, "bytes; text ends at x =",
          round(right_edge), "photo starts at", photo_x)


def touch_icon():
    with Image.open(ORIG / "hawkins-square-h.png") as icon:
        icon.resize((180, 180), Image.LANCZOS).save(ROOT / "apple-touch-icon.png", optimize=True)


if __name__ == "__main__":
    share_image()
    touch_icon()
