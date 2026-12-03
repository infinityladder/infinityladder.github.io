"""Generate the site's default social card and square logo.

Outputs (run from anywhere; paths are relative to the repo root):
  images/site/social-card.png   1200x630 Open Graph / Twitter card
  images/site/logo-square.png   512x512 logo on white, for schema.org Organization.logo

Requires Pillow. Uses the self-hosted fonts in fonts/ so the card matches the site.
Usage: python scripts/generate-social-card.py
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
LOGO = ROOT / "images/site/favicon.png"  # 512x512 mark, written by generate-brand-assets.py
SERIF = ROOT / "fonts/newsreader-latin.woff2"
SANS = ROOT / "fonts/space-grotesk-latin.woff2"

ACCENT = (0x1C, 0x6D, 0xD0)
STRONG = (0x0F, 0x4F, 0xA3)
INK = (0x0C, 0x11, 0x16)
LIGHT = (0xF6, 0xF8, 0xFF)

W, H = 1200, 630
SCALE = 2  # draw at 2x, then downsample for smooth edges


def font(path, size, weight):
    f = ImageFont.truetype(str(path), size * SCALE)
    try:
        f.set_variation_by_axes([weight])
    except OSError:
        pass
    return f


def social_card():
    w, h = W * SCALE, H * SCALE
    # Diagonal gradient from accent (top left) to strong (bottom right).
    vert = Image.linear_gradient("L").resize((w, h))
    horiz = Image.linear_gradient("L").rotate(90).transpose(Image.FLIP_LEFT_RIGHT).resize((w, h))
    grad = Image.blend(vert, horiz, 0.5)
    img = Image.composite(Image.new("RGB", (w, h), STRONG), Image.new("RGB", (w, h), ACCENT), grad)
    d = ImageDraw.Draw(img)

    # Subtle ladder-like bars top right, echoing the logo; kept clear of the text.
    bar = tuple(min(255, c + 18) for c in ACCENT)
    for i, length in enumerate((260, 380, 500)):
        y0 = (80 + i * 64) * SCALE
        d.rounded_rectangle((w - length * SCALE, y0, w + 40 * SCALE, y0 + 44 * SCALE),
                            radius=14 * SCALE, fill=bar)

    # Logo on a light rounded tile.
    pad = 80 * SCALE
    tile = 168 * SCALE
    d.rounded_rectangle((pad, pad, pad + tile, pad + tile), radius=36 * SCALE, fill=LIGHT)
    logo = Image.open(LOGO).convert("RGBA")
    inner = int(tile * 0.72)
    logo = logo.resize((inner, inner), Image.LANCZOS)
    off = pad + (tile - inner) // 2
    img.paste(logo, (off, off), logo)

    title = font(SERIF, 76, 600)
    sub = font(SANS, 36, 500)
    url = font(SANS, 26, 400)

    ty = 330 * SCALE
    d.text((pad, ty), "Infinity Ladder Technologies", font=title, fill=(255, 255, 255))
    d.text((pad, ty + 112 * SCALE), "Data, AI & HRIS Consulting · Android apps", font=sub, fill=LIGHT)
    d.text((pad, h - pad - 26 * SCALE), "infinityladdertechnologies.com  ·  Sydney, Australia",
           font=url, fill=(0xC9, 0xDA, 0xF5))

    img = img.resize((W, H), Image.LANCZOS)
    out = ROOT / "images/site/social-card.png"
    img.save(out, optimize=True)
    print("wrote", out)


def logo_square():
    size = 512
    img = Image.new("RGB", (size, size), (255, 255, 255))
    logo = Image.open(LOGO).convert("RGBA")
    inner = int(size * 0.8)
    logo = logo.resize((inner, inner), Image.LANCZOS)
    off = (size - inner) // 2
    img.paste(logo, (off, off), logo)
    out = ROOT / "images/site/logo-square.png"
    img.save(out, optimize=True)
    print("wrote", out)


if __name__ == "__main__":
    social_card()
    logo_square()
