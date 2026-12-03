#!/usr/bin/env python3
"""Generate the Infinity Ladder logo files from the mark's geometry.

The mark: four equal steps climbing to a dot, like a lowercase "i" and a
ladder, in white on a cyan-to-indigo disc.

    python scripts/generate-brand-assets.py

Needs pillow, numpy and fonttools. The Manrope font (SIL OFL) used for the
name is downloaded into scripts/.cache on first run.

Writes:
  images/site/logo/logo.svg                    the logo
  images/site/logo/logo-white.svg              one colour, for dark or photo backgrounds
  images/site/logo/logo-with-name.svg          logo + name, for light backgrounds
  images/site/logo/logo-with-name-on-dark.svg  logo + name, for dark backgrounds
  images/site/logo/png/                        PNG copies in common sizes
  favicon.ico, images/site/favicon*.png, apple-touch-icon.png

Then run scripts/generate-social-card.py, which builds the social card and
logo-square.png from images/site/favicon.png.
"""
import math
import urllib.request
from pathlib import Path

import numpy as np
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "images" / "site" / "logo"
CACHE = Path(__file__).resolve().parent / ".cache"
FONT_URL = "https://github.com/google/fonts/raw/main/ofl/manrope/Manrope%5Bwght%5D.ttf"

CYAN, INDIGO = "#06b6d4", "#4338ca"
INK, BLACK, WHITE = "#0b1020", "#000000", "#ffffff"
MUTED, MUTED_ON_DARK = "#4a5974", "#aab6d3"
GRADIENT = "gradient"
KNOCKOUT = "knockout"


# --------------------------------------------------------------- geometry ---
def _geometry(step=14.0, stroke=10.0, dot_r=6.5, gap=6.0, fit=64.0):
    """Four equal steps and a dot, centred in a 100 x 100 box."""
    pts = [(0, 0), (step, 0), (step, -step), (2 * step, -step), (2 * step, -2 * step),
           (3 * step, -2 * step), (3 * step, -3 * step)]
    dot = (3 * step, -3 * step - stroke / 2 - gap - dot_r)
    x0, x1 = -stroke / 2, 3 * step + max(stroke / 2, dot_r)
    y0, y1 = dot[1] - dot_r, stroke / 2
    s = fit / max(x1 - x0, y1 - y0)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2

    def t(x, y):
        return (round(50 + (x - cx) * s, 2), round(50 + (y - cy) * s, 2))

    return [t(*p) for p in pts], t(*dot), round(dot_r * s, 2), round(stroke * s, 2)


POINTS, DOT, DOT_R, STROKE = _geometry()


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


# -------------------------------------------------------------------- SVG ---
def _gradient_def(gid, x1, y1, x2, y2):
    return (f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" '
            f'x1="{x1:g}" y1="{y1:g}" x2="{x2:g}" y2="{y2:g}">'
            f'<stop offset="0" stop-color="{CYAN}"/><stop offset="1" stop-color="{INDIGO}"/>'
            f'</linearGradient>')


def _figure_svg(color, scale=1.0, dx=0.0, dy=0.0):
    pts = " ".join(f"{x * scale + dx:.2f},{y * scale + dy:.2f}" for x, y in POINTS)
    return (f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="{STROKE * scale:.2f}" '
            f'stroke-linecap="round" stroke-linejoin="round"/>'
            f'<circle cx="{DOT[0] * scale + dx:.2f}" cy="{DOT[1] * scale + dy:.2f}" r="{DOT_R * scale:.2f}" fill="{color}"/>')


def mark_svg_body(disc, figure, size=100.0, x=0.0, y=0.0, gid="il-g"):
    """The disc mark drawn into a size x size box at (x, y)."""
    k = size / 100
    fill = f"url(#{gid})" if disc == GRADIENT else disc
    defs = _gradient_def(gid, x, y + size, x + size, y) if disc == GRADIENT else ""
    circle = f'<circle cx="{x + 50 * k:.2f}" cy="{y + 50 * k:.2f}" r="{50 * k:.2f}"'
    if figure == KNOCKOUT:
        mid = f"{gid}-m"
        defs += (f'<mask id="{mid}" maskUnits="userSpaceOnUse">{circle} fill="#fff"/>'
                 f'{_figure_svg("#000", k, x, y)}</mask>')
        return f"<defs>{defs}</defs>{circle} fill=\"{fill}\" mask=\"url(#{mid})\"/>"
    return (f"<defs>{defs}</defs>" if defs else "") + f'{circle} fill="{fill}"/>' + _figure_svg(figure, k, x, y)


def svg_doc(w, h, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:g} {h:g}" width="{w:g}" height="{h:g}" '
            f'role="img" aria-label="{title}"><title>{title}</title>{body}</svg>\n')


# ------------------------------------------------------------------ fonts ---
def fonts():
    CACHE.mkdir(parents=True, exist_ok=True)
    var = CACHE / "Manrope-var.ttf"
    if not var.exists():
        urllib.request.urlretrieve(FONT_URL, var)
    out = {}
    for weight in (800, 500):
        path = CACHE / f"Manrope-{weight}.ttf"
        if not path.exists():
            instancer.instantiateVariableFont(TTFont(var), {"wght": weight}).save(path)
        out[weight] = (path, TTFont(path))
    return out


class Line:
    """One line of text laid out from the font's own advances (no kerning)."""

    def __init__(self, font, text, size, tracking_em, color):
        path, tt = font
        self.path, self.tt, self.text, self.size, self.color = path, tt, text, size, color
        upm = tt["head"].unitsPerEm
        cmap, hmtx = tt.getBestCmap(), tt["hmtx"]
        self.k = size / upm
        self.glyphs, x = [], 0.0
        for i, ch in enumerate(text):
            name = cmap[ord(ch)]
            self.glyphs.append((ch, name, x))
            x += hmtx[name][0] * self.k + (tracking_em * size if i < len(text) - 1 else 0)
        self.width = x
        glyf = tt["glyf"]
        tops = [glyf[n].yMax for _, n, _ in self.glyphs if hasattr(glyf[n], "yMax")]
        bots = [glyf[n].yMin for _, n, _ in self.glyphs if hasattr(glyf[n], "yMin")]
        self.ascent = max(tops) * self.k   # above the baseline
        self.descent = -min(bots) * self.k  # below the baseline

    def svg(self, x, baseline):
        gs = self.tt.getGlyphSet()
        parts = []
        for _, name, gx in self.glyphs:
            pen = SVGPathPen(gs)
            gs[name].draw(pen)
            d = pen.getCommands()
            if d:
                parts.append(f'<path transform="translate({x + gx:.2f} {baseline:.2f}) '
                             f'scale({self.k:.5f} {-self.k:.5f})" d="{d}"/>')
        return f'<g fill="{self.color}">{"".join(parts)}</g>'

    def draw(self, draw, x, baseline, scale, ss):
        """x and baseline in output pixels; scale = output pixels per layout unit."""
        f = ImageFont.truetype(str(self.path), round(self.size * scale * ss))
        for ch, _, gx in self.glyphs:
            draw.text(((x + gx * scale) * ss, baseline * ss), ch, font=f, fill=self.color, anchor="ls")


def text_block(F, dark, main_size=53, sub_size=17):
    """infinity ladder / TECHNOLOGIES, sized against a 100-unit mark."""
    main = Line(F[800], "infinity ladder", main_size, -0.03, WHITE if dark else INK)
    sub = Line(F[500], "TECHNOLOGIES", sub_size, 0.34, MUTED_ON_DARK if dark else MUTED)
    gap = 0.32 * main.size
    return main, sub, gap


# ---------------------------------------------------------------- raster ---
def _supersample(size):
    return max(2, min(8, 2048 // max(size, 1)))


def _gradient(w, h, x0, y0, x1, y1):
    """Linear gradient image over pixel coords (start -> end)."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dx, dy = x1 - x0, y1 - y0
    t = np.clip(((xx - x0) * dx + (yy - y0) * dy) / (dx * dx + dy * dy), 0, 1)[..., None]
    a, b = np.array(hex_rgb(CYAN), np.float32), np.array(hex_rgb(INDIGO), np.float32)
    return (a * (1 - t) + b * t).astype(np.uint8)


def _figure_mask(w, h, k, dx, dy, boost=1.0):
    m = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(m)
    sw = STROKE * boost * k
    pts = [((x + dx) * k, (y + dy) * k) for x, y in POINTS]
    h = sw / 2
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):  # every segment is horizontal or vertical
        d.rectangle([min(ax, bx) - (h if ax == bx else 0), min(ay, by) - (h if ay == by else 0),
                     max(ax, bx) + (h if ax == bx else 0), max(ay, by) + (h if ay == by else 0)], fill=255)
    for x, y in pts:  # round joins and caps
        d.ellipse([x - sw / 2, y - sw / 2, x + sw / 2, y + sw / 2], fill=255)
    r = DOT_R * min(boost, 1.15) * k
    cx, cy = (DOT[0] + dx) * k, (DOT[1] + dy) * k
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
    return np.asarray(m, np.float32) / 255


def _finish(rgb, alpha, size):
    arr = np.dstack([rgb, (np.clip(alpha, 0, 1) * 255).astype(np.uint8)])
    img = Image.fromarray(arr, "RGBA").convert("RGBa")
    return img.resize(size, Image.LANCZOS).convert("RGBA")


def _fill(w, h, color):
    if color == GRADIENT:
        return _gradient(w, h, 0, h, w, 0)
    return np.broadcast_to(np.array(hex_rgb(color), np.uint8), (h, w, 3)).copy()


def boost_for(size):
    return 1.3 if size <= 24 else 1.12 if size <= 32 else 1.0


def render_mark(size, disc, figure, shape="disc", ss=None):
    """shape: disc (transparent corners) or square (full bleed, for app icons)."""
    ss = ss or _supersample(size)
    S = size * ss
    k = S / 100
    base = _fill(S, S, disc).astype(np.float32)
    if shape == "disc":
        m = Image.new("L", (S, S), 0)
        ImageDraw.Draw(m).ellipse([0, 0, S - 1, S - 1], fill=255)
        alpha = np.asarray(m, np.float32) / 255
    else:
        alpha = np.ones((S, S), np.float32)
    fig = _figure_mask(S, S, k, 0, 0, boost_for(size))
    if figure == KNOCKOUT:
        return _finish(base.astype(np.uint8), alpha * (1 - fig), (size, size))
    col = np.array(hex_rgb(figure), np.float32)
    rgb = base * (1 - fig[..., None]) + col * fig[..., None]
    return _finish(rgb.astype(np.uint8), alpha, (size, size))


# ---------------------------------------------------------------- lockups ---
def lockup_layout(F, dark):
    """The mark with the name to its right."""
    main, sub, gap = text_block(F, dark)
    block_h = main.ascent + gap + sub.ascent
    tx = 100 + 25
    b1 = 50 - block_h / 2 + main.ascent
    b2 = b1 + gap + sub.ascent
    w = tx + max(main.width, sub.width)
    h = max(100, b1 + main.descent)
    return w, h, (0, 0), [(main, tx, b1), (sub, tx, b2)]


def lockup_svg(F, dark):
    w, h, mark_at, lines = lockup_layout(F, dark)
    body = mark_svg_body(GRADIENT, WHITE, 100, *mark_at)
    body += "".join(line.svg(x, b) for line, x, b in lines)
    return svg_doc(round(w, 2), round(h, 2), body, "Infinity Ladder Technologies")


def lockup_png(F, dark, height):
    w, h, mark_at, lines = lockup_layout(F, dark)
    scale = height / h
    width = math.ceil(w * scale)
    ss = 4
    canvas = Image.new("RGBA", (width * ss, height * ss), (0, 0, 0, 0))
    m = render_mark(round(100 * scale) * ss, GRADIENT, WHITE, ss=1)
    canvas.alpha_composite(m, (round(mark_at[0] * scale * ss), round(mark_at[1] * scale * ss)))
    d = ImageDraw.Draw(canvas)
    for line, x, b in lines:
        line.draw(d, x * scale, b * scale, scale, ss)
    return canvas.convert("RGBa").resize((width, height), Image.LANCZOS).convert("RGBA")


# ------------------------------------------------------------------ write ---
PNG_SIZES = [16, 32, 48, 64, 128, 256, 512, 1024]


def main():
    F = fonts()
    site = ROOT / "images" / "site"
    png = OUT / "png"
    png.mkdir(parents=True, exist_ok=True)

    (OUT / "logo.svg").write_text(svg_doc(100, 100, mark_svg_body(GRADIENT, WHITE), "Infinity Ladder"), encoding="utf-8")
    (OUT / "logo-white.svg").write_text(svg_doc(100, 100, mark_svg_body(WHITE, KNOCKOUT), "Infinity Ladder"), encoding="utf-8")
    (OUT / "logo-with-name.svg").write_text(lockup_svg(F, False), encoding="utf-8")
    (OUT / "logo-with-name-on-dark.svg").write_text(lockup_svg(F, True), encoding="utf-8")

    for s in PNG_SIZES:
        render_mark(s, GRADIENT, WHITE).save(png / f"logo-{s}.png", optimize=True)
    render_mark(512, WHITE, KNOCKOUT).save(png / "logo-white-512.png", optimize=True)
    lockup_png(F, False, 256).save(png / "logo-with-name-256.png", optimize=True)
    lockup_png(F, True, 256).save(png / "logo-with-name-on-dark-256.png", optimize=True)

    # Site icons. The apple-touch icon is a full square: iOS rounds the corners itself.
    render_mark(16, GRADIENT, WHITE).save(site / "favicon-16x16.png", optimize=True)
    render_mark(32, GRADIENT, WHITE).save(site / "favicon-32x32.png", optimize=True)
    render_mark(512, GRADIENT, WHITE).save(site / "favicon.png", optimize=True)
    render_mark(180, GRADIENT, WHITE, "square").save(site / "apple-touch-icon.png", optimize=True)
    icons = [render_mark(s, GRADIENT, WHITE) for s in (48, 32, 16)]
    icons[0].save(ROOT / "favicon.ico", sizes=[(48, 48), (32, 32), (16, 16)], append_images=icons[1:])

    print("Wrote", OUT.relative_to(ROOT))


if __name__ == "__main__":
    main()
