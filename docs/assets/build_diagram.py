#!/usr/bin/env python3
"""Build the README diagram (docs/assets/how-it-works-{light,dark}.svg).

Left: the loop henshin runs on every request. Right: what the user gains, colour-matched
to the step that produces it. Text is outlined (Lato, SIL OFL) like the logo.

    python3 docs/assets/build_diagram.py
"""
import math
from pathlib import Path

from build_logo import LATO_BOLD, LATO_MED, enso, text_path

HERE = Path(__file__).resolve().parent
W, H = 1000, 440
CX, CY, R = 262, 220, 150
GREEN, YELLOW, PINK, ORANGE = "#5fae3a", "#e3a21a", "#e0567f", "#ee8a4f"
THEMES = {
    "light": {"ink": "#1f2328", "muted": "#59636e", "card": "#f6f8fa", "line": "#d0d7de", "arrow": "#8c959f"},
    "dark": {"ink": "#e6edf3", "muted": "#9198a1", "card": "#161b22", "line": "#30363d", "arrow": "#6e7681"},
}
STEPS = [  # angle on the loop, title, subtitle, accent
    (-90, "You ask", "a feature, a fix, an idea", "#8c959f"),
    (0, "It challenges", "better way? hidden risk?", GREEN),
    (90, "It builds", "test-first, reviewed, guarded", YELLOW),
    (180, "It learns", "each catch becomes a rule", PINK),
]
GAINS = [
    (GREEN, "Better solutions", "Your shortcuts get questioned before code is written."),
    (YELLOW, "Code that works", "Tests pass, specialists review, risky moves are blocked."),
    (PINK, "Fewer repeat mistakes", "Every catch becomes a rule the next session starts with."),
    (ORANGE, "No babysitting", "It learns and keeps itself current while you work."),
]


def text(t, x, y, size, color, font=LATO_MED, anchor="start", tracking=0.0):
    _, width = text_path(font, t, size, 0, 0, tracking)
    x0 = x - width / 2 if anchor == "middle" else x
    d, _ = text_path(font, t, size, x0, y, tracking)
    return f'<path d="{d}" fill="{color}"/>'


def arc(a0, a1, color):
    """Arc on the loop from angle a0 to a1 (degrees, clockwise) ending in an arrowhead."""
    p = lambda a: (CX + R * math.cos(math.radians(a)), CY + R * math.sin(math.radians(a)))
    (x0, y0), (x1, y1) = p(a0), p(a1)
    head_a = math.radians(a1)
    tx, ty = -math.sin(head_a), math.cos(head_a)          # tangent (clockwise)
    nx, ny = math.cos(head_a), math.sin(head_a)            # normal
    tip = (x1 + tx * 7, y1 + ty * 7)
    left = (x1 + nx * 6, y1 + ny * 6)
    right = (x1 - nx * 6, y1 - ny * 6)
    return (f'<path d="M{x0:.1f},{y0:.1f} A{R},{R} 0 0 1 {x1:.1f},{y1:.1f}" fill="none" '
            f'stroke="{color}" stroke-width="2"/>'
            f'<path d="M{left[0]:.1f},{left[1]:.1f} L{tip[0]:.1f},{tip[1]:.1f} L{right[0]:.1f},{right[1]:.1f}Z" '
            f'fill="{color}"/>')


def node(angle, title, sub, accent, c):
    x = CX + R * math.cos(math.radians(angle))
    y = CY + R * math.sin(math.radians(angle))
    w, h = 196, 58
    return (f'<rect x="{x - w / 2:.1f}" y="{y - h / 2:.1f}" width="{w}" height="{h}" rx="12" '
            f'fill="{c["card"]}" stroke="{c["line"]}"/>'
            f'<circle cx="{x - w / 2 + 18:.1f}" cy="{y - 7:.1f}" r="5" fill="{accent}"/>'
            + text(title, x - w / 2 + 31, y - 1.5, 17, c["ink"], LATO_BOLD)
            + text(sub, x - w / 2 + 18, y + 18, 12.5, c["muted"]))


def build(theme):
    c = THEMES[theme]
    parts = [f'<rect width="{W}" height="{H}" rx="16" fill="{c["card"] if theme == "dark" else "#ffffff"}" '
             f'stroke="{c["line"]}"/>']
    # loop arrows between the nodes (gaps leave room for the cards)
    for a0, a1 in ((-90 + 45, -16), (16, 90 - 46), (90 + 45, 180 - 16), (180 + 16, 270 - 46)):
        parts.append(arc(a0, a1, c["arrow"]))
    # centre: the ensō and a caption
    parts.append(enso(CX, CY - 12, 26, 26 * 0.36))
    parts.append(text("smarter", CX, CY + 36, 13, c["muted"], anchor="middle"))
    parts.append(text("every loop", CX, CY + 52, 13, c["muted"], anchor="middle"))
    parts += [node(*s, c) for s in STEPS]
    # gains
    gx = 548
    parts.append(text("WHAT YOU GAIN", gx, 74, 13, c["muted"], tracking=0.14))
    for i, (accent, title, line) in enumerate(GAINS):
        y = 120 + i * 78
        parts.append(f'<rect x="{gx}" y="{y - 20}" width="4" height="52" rx="2" fill="{accent}"/>')
        parts.append(text(title, gx + 20, y + 2, 20, c["ink"], LATO_BOLD))
        parts.append(text(line, gx + 20, y + 26, 14.5, c["muted"]))
    title = "How henshin works, and what you gain"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
            f'role="img" aria-label="{title}"><title>{title}</title>{"".join(parts)}</svg>\n')


if __name__ == "__main__":
    for theme in THEMES:
        out = HERE / f"how-it-works-{theme}.svg"
        out.write_text(build(theme))
        print("wrote", out.relative_to(HERE.parents[1]))
