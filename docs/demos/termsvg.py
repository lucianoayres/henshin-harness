"""Render scripted terminal sessions as looping, animated SVGs (no dependencies).

The output is pure SVG + CSS keyframes, so it animates inside a GitHub README
(<img src="...svg">), where scripts are stripped.

Markup for a line: "{g}green{/} plain {d}dim{/}". Styles: g r y c m d b.
"{{" is a literal "{".
"""
from xml.sax.saxutils import escape

CW, LH, FS = 8.4, 20, 14          # char width, line height, font size (px)
PAD, BAR = 16, 30                 # inner padding, title bar height
STYLES = {"g": "#7ee787", "r": "#ff7b72", "y": "#e3b341", "c": "#79c0ff",
          "m": "#d2a8ff", "d": "#8b949e", "b": "#ffffff"}
FG, BG, USER_BG = "#e6edf3", "#0d1117", "#1c2430"
FONT = ("ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,"
        "'DejaVu Sans Mono','Liberation Mono',monospace")


def parse(markup):
    """Return [(style or None, text)] for one line of markup."""
    spans, style, buf, i = [], None, "", 0
    while i < len(markup):
        if markup.startswith("{{", i):
            buf += "{"; i += 2; continue
        if markup[i] == "{":
            end = markup.find("}", i)
            tag = markup[i + 1:end] if end != -1 else None
            if tag == "/" or tag in STYLES:
                if buf:
                    spans.append((style, buf)); buf = ""
                style = None if tag == "/" else tag
                i = end + 1; continue
        buf += markup[i]; i += 1
    if buf:
        spans.append((style, buf))
    return spans


def visible_len(markup):
    return sum(len(t) for _, t in parse(markup))


class Row:
    def __init__(self, markup, t, typed=None, user=False):
        self.markup, self.t, self.typed, self.user = markup, t, typed, user


class Demo:
    def __init__(self, title, cols=92, rows=22, hold=4.0):
        self.title, self.cols, self.rows, self.hold = title, cols, rows, hold
        self.t = 0.4
        self.scenes = [[]]
        self.scene_starts = [0.0]

    # --- script API -------------------------------------------------------
    def wait(self, s):
        self.t += s
        return self

    def clear(self, pause=0.0):
        self.t += pause
        self.scenes.append([])
        self.scene_starts.append(self.t)
        return self

    def line(self, markup="", delay=0.12, user=False):
        self.t += delay
        self.scenes[-1].append(Row(markup, self.t, user=user))
        return self

    def lines(self, markups, delay=0.12, user=False):
        for m in markups:
            self.line(m, delay, user)
        return self

    def type(self, prompt, text, cps=30.0, after=0.5, user=False):
        """Show `prompt`, then type `text` character by character."""
        self.t += 0.3
        start, dur = self.t, max(len(text) / cps, 0.2)
        row = Row(prompt + text.replace("{", "{{"), start,
                  typed=(visible_len(prompt), len(text), start, start + dur), user=user)
        self.scenes[-1].append(row)
        self.t += dur + after
        return self

    # --- rendering --------------------------------------------------------
    @property
    def total(self):
        return round(self.t + self.hold, 3)

    def size(self):
        return (round(self.cols * CW + 2 * PAD, 1),
                round(self.rows * LH + BAR + 2 * PAD - 4, 1))

    def render(self):
        total = self.total
        pct = lambda t: f"{min(max(t / total * 100, 0), 100):.3f}%"
        w, h = self.size()
        css, body, n = [], [], [0]

        def anim(frames, timing="step-end"):
            """frames: [(time, 'decl;decl')] -> keyframe name."""
            n[0] += 1
            name = f"k{n[0]}"
            parts = []
            for t, decl, *tf in frames:
                f = tf[0] if tf else timing
                parts.append(f"{pct(t)}{{{decl};animation-timing-function:{f}}}")
            css.append(f"@keyframes {name}{{{''.join(parts)}}}")
            css.append(f".{name}{{animation:{name} {total}s infinite}}")
            return name

        def text_el(x, y, markup):
            spans = parse(markup)
            length = sum(len(t) for _, t in spans)
            if not length:
                return ""
            inner = "".join(
                f'<tspan class="s{s}">{escape(t)}</tspan>' if s else escape(t)
                for s, t in spans)
            return (f'<text x="{x:.1f}" y="{y:.1f}" textLength="{length * CW:.1f}" '
                    f'lengthAdjust="spacingAndGlyphs">{inner}</text>')

        top = BAR + PAD
        for si, rows in enumerate(self.scenes):
            start = self.scene_starts[si]
            end = self.scene_starts[si + 1] if si + 1 < len(self.scenes) else total
            frames = [(0, "opacity:0")] if start > 0 else [(0, "opacity:1")]
            if start > 0:
                frames.append((start, "opacity:1"))
            if end < total:
                frames.append((end, "opacity:0"))
            frames.append((total, f"opacity:{1 if end >= total else 0}"))
            scene_cls = anim(frames)
            # scroll when rows overflow the window
            scroll = [(0, "transform:translateY(0px)")]
            for i, r in enumerate(rows):
                if i >= self.rows:
                    scroll.append((r.t, f"transform:translateY({-(i - self.rows + 1) * LH}px)"))
            scroll.append((total, scroll[-1][1]))
            scroll_cls = anim(scroll) if len(scroll) > 2 else ""
            last = si == len(self.scenes) - 1
            body.append(f'<g class="{"" if last else "x "}{scene_cls}"><g class="{scroll_cls}">')
            for i, r in enumerate(rows):
                y = top + i * LH
                row_cls = anim([(0, "opacity:0"), (r.t, "opacity:1"), (total, "opacity:1")])
                g = [f'<g class="{row_cls}">']
                if r.user:
                    g.append(f'<rect x="{PAD - 6}" y="{y - LH + 5}" width="{w - 2 * PAD + 12:.1f}" '
                             f'height="{LH}" rx="3" fill="{USER_BG}"/>')
                g.append(text_el(PAD, y, r.markup))
                if r.typed:
                    col, nchar, ts, te = r.typed
                    x0, width = PAD + col * CW, nchar * CW
                    move = anim([(0, "transform:translateX(0px);opacity:1"),
                                 (ts, "transform:translateX(0px);opacity:1", f"steps({nchar},end)"),
                                 (te, f"transform:translateX({width:.1f}px);opacity:1"),
                                 (te + 0.5, f"transform:translateX({width:.1f}px);opacity:0"),
                                 (total, f"transform:translateX({width:.1f}px);opacity:0")])
                    bg = USER_BG if r.user else BG
                    g.append(f'<g class="x {move}"><rect x="{x0:.1f}" y="{y - LH + 5}" '
                             f'width="{width + CW:.1f}" height="{LH}" fill="{bg}"/>'
                             f'<rect x="{x0:.1f}" y="{y - LH + 6}" width="{CW:.1f}" '
                             f'height="{LH - 2}" fill="{FG}" opacity=".75"/></g>')
                g.append("</g>")
                body.append("".join(g))
            body.append("</g></g>")

        style = (f"text{{font-family:{FONT};font-size:{FS}px;fill:{FG};white-space:pre}}"
                 + "".join(f".s{k}{{fill:{v}}}" for k, v in STYLES.items())
                 + ".sb{font-weight:700}" + "".join(css)
                 # reduced motion: no animation, show the final scene as a still
                 + "@media (prefers-reduced-motion:reduce){*{animation:none!important}.x{display:none}}")
        title = escape(self.title, {'"': "&quot;"})
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" role="img" aria-label="{title}">'
            f"<title>{title}</title><style>{style}</style>"
            f'<rect width="{w}" height="{h}" rx="10" fill="{BG}" stroke="#30363d"/>'
            f'<circle cx="20" cy="15" r="5.5" fill="#ff5f57"/>'
            f'<circle cx="38" cy="15" r="5.5" fill="#febc2e"/>'
            f'<circle cx="56" cy="15" r="5.5" fill="#28c840"/>'
            f'<text x="{w / 2:.1f}" y="19" text-anchor="middle" class="sd" '
            f'style="font-size:12px">{title}</text>'
            f'<line x1="0" y1="{BAR}" x2="{w}" y2="{BAR}" stroke="#21262d"/>'
            f'<svg x="0" y="{BAR}" width="{w}" height="{h - BAR}" '
            f'viewBox="0 {BAR} {w} {h - BAR}">{"".join(body)}</svg>'
            "</svg>\n")
