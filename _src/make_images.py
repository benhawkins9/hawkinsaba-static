#!/usr/bin/env python3
"""Make the site's processed images. Run from the site folder:

    py -I _src/make_images.py

1. Logos: the approved logo files have a flat pinkish-white background that
   shows as a box on the ivory page. This removes that background (colour to
   alpha), working from the untouched copies in _src/originals/.
2. Share image: images/og-share.jpg (1200x630), used when the site is linked
   in texts, email and social posts.
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

SRC = Path(__file__).resolve().parent
ROOT = SRC.parent
IMG = ROOT / "images"
ORIG = SRC / "originals"
FONTS = SRC / "fonts"


def border_color(im):
    """Median colour of the outermost pixel ring = the flat background."""
    a = np.asarray(im.convert("RGB"))
    ring = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]])
    return np.median(ring, axis=0)


def color_to_alpha(im, bg):
    """Colour-to-alpha for dark artwork on a light background.

    Each pixel is unblended from the background. Only pixels darker than the
    background count as artwork: lighter specks are compression halo and would
    show as a white fringe on darker backgrounds.
    """
    a = np.asarray(im.convert("RGB"), dtype=np.float64) / 255.0
    b = np.asarray(bg, dtype=np.float64) / 255.0
    alpha = np.zeros(a.shape[:2])
    for i in range(3):
        darker = (b[i] - a[..., i]) / max(b[i], 1e-6)
        alpha = np.maximum(alpha, darker)
    alpha = np.clip(alpha, 0.0, 1.0)
    alpha[alpha < 0.08] = 0.0  # background compression noise
    alpha[alpha > 0.96] = 1.0
    fg = (a - (1.0 - alpha[..., None]) * b) / np.maximum(alpha, 1e-6)[..., None]
    fg = np.clip(fg, 0.0, 1.0)
    fg[alpha == 0] = 0.0
    rgba = np.dstack([fg, alpha])
    return Image.fromarray(np.round(rgba * 255).astype(np.uint8), "RGBA")


def logos():
    for name in ("logo-mauve.webp", "logo-rainwater.webp"):
        im = Image.open(ORIG / name)
        out = color_to_alpha(im, border_color(im))
        out.save(IMG / name, "WEBP", quality=90, alpha_quality=100, method=6)
        print(name, out.size, (IMG / name).stat().st_size, "bytes")


def share_image():
    W, H, M = 1200, 630, 80
    ivory, plum = (250, 246, 240), (70, 35, 51)
    blue, muted, mauve = (29, 58, 73), (94, 83, 78), (152, 102, 114)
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

    logo = Image.open(IMG / "logo-mauve.webp").convert("RGBA")
    lw = 380
    lh = round(logo.height * lw / logo.width)
    logo = logo.resize((lw, lh), Image.LANCZOS)
    top = 84
    img.paste(logo, (M, top), logo)

    serif = ImageFont.truetype(str(FONTS / "newsreader-36-400.ttf"), 70)
    semi = ImageFont.truetype(str(FONTS / "inter-600.ttf"), 27)
    reg = ImageFont.truetype(str(FONTS / "inter-500.ttf"), 25)
    y = top + lh + 46
    for line in ("Individualized", "ABA Therapy"):
        draw.text((M - 3, y), line, font=serif, fill=plum)
        y += 80
    y += 22
    draw.rectangle([M, y, M + 2, y + 66], fill=mauve)
    who = "Jessie Hawkins, M.Ed., BCBA, LBA"
    draw.text((M + 20, y + 2), who, font=semi, fill=blue)
    draw.text((M + 20, y + 40), "Ocean Springs, Mississippi", font=reg, fill=muted)

    right_edge = M + 20 + draw.textlength(who, font=semi)
    assert right_edge < photo_x - 24, f"text runs into the photo ({right_edge})"
    assert y + 66 < H - 40, "text block too tall"
    out = IMG / "og-share.jpg"
    img.save(out, "JPEG", quality=88, optimize=True, progressive=True)
    print(out.name, img.size, out.stat().st_size, "bytes; text ends at x =",
          round(right_edge), "photo starts at", photo_x)


if __name__ == "__main__":
    logos()
    share_image()
