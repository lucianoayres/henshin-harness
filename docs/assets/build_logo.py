#!/usr/bin/env python3
"""Build the henshin logo SVGs (docs/assets/*.svg).

The mark is an ensō, the open brush circle of Zen calligraphy: a form that is never
finished, which suits an agent harness that keeps changing. Text is converted to
outlines (Lato and Noto Sans CJK, both SIL OFL), so the SVGs render identically
everywhere without fonts.

    python3 docs/assets/build_logo.py
"""
import math
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

HERE = Path(__file__).resolve().parent
LATO_BOLD = "/usr/share/fonts/truetype/lato/Lato-Bold.ttf"
LATO_MED = "/usr/share/fonts/truetype/lato/Lato-Medium.ttf"
CJK = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
THEMES = {"light": {"ink": "#111214", "muted": "#8a8a90"},
          "dark": {"ink": "#ffffff", "muted": "#8e8e93"}}


def text_path(font_file, text, size, x, y, tracking=0.0, font_number=0):
    """Outline `text` with its baseline at (x, y). Returns (svg path d, advance width)."""
    font = TTFont(font_file, fontNumber=font_number)
    cmap, glyphs = font.getBestCmap(), font.getGlyphSet()
    scale = size / font["head"].unitsPerEm
    pen = SVGPathPen(glyphs)
    cursor = 0.0
    for ch in text:
        name = cmap[ord(ch)]
        glyphs[name].draw(TransformPen(pen, (scale, 0, 0, -scale, x + cursor, y)))
        cursor += glyphs[name].width * scale + tracking * size
    return pen.getCommands(), cursor - tracking * size


def lerp_color(t):
    """Colour along the stroke: green at the start, through yellow, to pink."""
    stops = [(0.0, (0x7c, 0xc0, 0x4f)), (0.5, (0xf1, 0xb8, 0x3c)), (1.0, (0xee, 0x6f, 0x9c))]
    for (t0, c0), (t1, c1) in zip(stops, stops[1:]):
        if t <= t1:
            k = (t - t0) / (t1 - t0)
            return "#" + "".join(f"{round(a + (b - a) * k):02x}" for a, b in zip(c0, c1))
    return "#ee6f9c"


def enso(cx, cy, r, width, start=-52, sweep=322, steps=140):
    """A brush ring that changes colour along its length: pressed hard at the start,
    lifted to a fine tail at the end. Drawn as overlapping slices so the colour can
    follow the stroke (SVG gradients can't)."""
    def edge(t):
        a = math.radians(start + sweep * t)
        lift = max(0.0, (t - 0.62) / 0.38)
        w = width * (0.78 + 0.22 * math.sin(math.pi * min(t * 1.6, 1))) * (1 - 0.92 * lift ** 1.6)
        w = max(w, width * 0.05)
        return ((cx + (r + w / 2) * math.cos(a), cy + (r + w / 2) * math.sin(a)),
                (cx + (r - w / 2) * math.cos(a), cy + (r - w / 2) * math.sin(a)))

    parts = []
    for i in range(steps):
        t0, t1 = i / steps, min((i + 1.6) / steps, 1)
        (o0, i0), (o1, i1) = edge(t0), edge(t1)
        d = f"M{o0[0]:.2f},{o0[1]:.2f} L{o1[0]:.2f},{o1[1]:.2f} L{i1[0]:.2f},{i1[1]:.2f} L{i0[0]:.2f},{i0[1]:.2f}Z"
        parts.append(f'<path d="{d}" fill="{lerp_color(t0)}"/>')
    # rounded, pressed start of the stroke
    (o, i_) = edge(0)
    sx, sy = (o[0] + i_[0]) / 2, (o[1] + i_[1]) / 2
    rad = math.dist(o, i_) / 2
    parts.insert(0, f'<circle cx="{sx:.2f}" cy="{sy:.2f}" r="{rad:.2f}" fill="{lerp_color(0)}"/>')
    return "".join(parts)


def mark(cx, cy, r):
    return enso(cx, cy, r, r * 0.36)


def svg(w, h, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" role="img" aria-label="{title}"><title>{title}</title>'
            f"{body}</svg>\n")


def build():
    out = {}
    # the mark alone (avatar / favicon)
    out["mark.svg"] = svg(256, 256, mark(128, 128, 88),
                          "henshin")
    for theme, c in THEMES.items():
        # wordmark: mark + "henshin" / "harness", with 変身 / TRANSFORMATION above
        kana, _ = text_path(CJK, "変身", 15, 132, 46, font_number=0)
        cap, _ = text_path(LATO_MED, "/ TRANSFORMATION", 13, 166, 45.5, tracking=0.12)
        word, ww = text_path(LATO_BOLD, "henshin", 64, 128, 110, tracking=-0.01)
        sub, _ = text_path(LATO_MED, "harness", 34, 131, 150, tracking=0.0)
        body = (mark(60, 100, 42)
                + f'<path d="{kana}" fill="{c["muted"]}"/><path d="{cap}" fill="{c["muted"]}"/>'
                + f'<path d="{word}" fill="{c["ink"]}"/><path d="{sub}" fill="{c["muted"]}"/>')
        out[f"logo-{theme}.svg"] = svg(round(128 + ww + 12), 172, body, "henshin harness")
    return out


if __name__ == "__main__":
    for name, content in build().items():
        (HERE / name).write_text(content)
        print("wrote", (HERE / name).relative_to(HERE.parents[1]))
