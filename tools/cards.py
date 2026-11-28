"""Cards for the GitHub profile README, in the night palette of ioannisantoniadis.github.io: the site card, the
link buttons, the latest study and one tile per learning book. Dark cards read on both GitHub themes, so each
card is one file. Run from the repo root: python3 tools/cards.py (writes assets/cards/*.svg)."""

import math
from pathlib import Path

NIGHT, INK, MUTED, LINE, GLOW = "#0a0e16", "#e7eaf2", "#8f99ad", "#5fb0c4", "#f4c35a"
EDGE = "#262d3c"
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
OUT = Path("assets/cards")

WELLS = [(-0.95, -0.35, 0.55, 0.10), (0.25, 0.42, 0.75, 0.06), (1.05, -0.25, 0.45, 0.14), (-0.2, -0.6, 0.35, 0.05), (0.7, 0.62, 0.3, 0.04)]


def f(x: float, y: float) -> float:  # the site's loss landscape
    v = 0.11 * (x * x + 1.7 * y * y) + 0.03 * x
    for a, b, d, s in WELLS:
        v -= d * math.exp(-((x - a) ** 2 + (y - b) ** 2) / s)
    return v + 0.035 * math.sin(4.2 * x + 1) * math.cos(5.1 * y)


def contours(w: int, h: int, x0: float, x1: float, yc: float = 0.0, step: int = 8, levels: int = 14) -> str:
    """Marching-squares contour lines of f over [x0, x1], as SVG paths fading with height."""
    sx = w / (x1 - x0)
    ytop = yc + h / sx / 2
    nx, ny = w // step + 2, h // step + 2
    g = [[f(x0 + i * step / sx, ytop - j * step / sx) for i in range(nx)] for j in range(ny)]
    lo, hi = min(map(min, g)), max(map(max, g))
    paths = []
    for L in range(1, levels):
        t = L / levels
        lv = lo + (hi - lo) * t * t
        d = []
        for j in range(ny - 1):
            for i in range(nx - 1):
                a, b, e, dd = g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i]
                k = (a > lv) | ((b > lv) << 1) | ((e > lv) << 2) | ((dd > lv) << 3)
                if k in (0, 15):
                    continue
                px, py = i * step, j * step
                top = (px + step * (lv - a) / (b - a), py)
                right = (px + step, py + step * (lv - b) / (e - b))
                bot = (px + step * (lv - dd) / (e - dd), py + step)
                left = (px, py + step * (lv - a) / (dd - a))
                seg = {1: [left, top], 2: [top, right], 3: [left, right], 4: [right, bot], 5: [left, top, right, bot],
                       6: [top, bot], 7: [left, bot], 8: [left, bot], 9: [top, bot], 10: [left, bot, top, right],
                       11: [right, bot], 12: [left, right], 13: [top, right], 14: [left, top]}[k]
                for s in range(0, len(seg), 2):
                    (ax, ay), (bx, by) = seg[s], seg[s + 1]
                    d.append(f"M{ax:.0f} {ay:.0f}L{bx:.0f} {by:.0f}")
        if d:
            paths.append(f'<path opacity="{0.08 + 0.32 * (1 - t):.2f}" d="{"".join(d)}"/>')
    return f'<g fill="none" stroke="{LINE}" stroke-width="1">{"".join(paths)}</g>'


def svg(w: int, h: int, label: str, body: str, rx: int = 12) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" '
            f'aria-label="{label}" font-family="{SANS}">\n<rect width="{w}" height="{h}" rx="{rx}" fill="{NIGHT}"/>\n'
            f'{body}\n<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="{rx}" fill="none" stroke="{EDGE}"/>\n</svg>\n')


def text(x, y, t, size, color=INK, weight=400, font=SANS, anchor="start", spacing=None):
    sp = f' letter-spacing="{spacing}"' if spacing else ""
    return (f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{weight}" fill="{color}" '
            f'text-anchor="{anchor}"{sp}>{t}</text>')


def site() -> str:
    w, h = 880, 170
    fade = ('<defs><linearGradient id="s" x1="0" x2="1"><stop offset="0" stop-color="#0a0e16" stop-opacity="0.96"/>'
            '<stop offset="0.55" stop-color="#0a0e16" stop-opacity="0.75"/><stop offset="1" stop-color="#0a0e16" stop-opacity="0.1"/>'
            '</linearGradient></defs>')
    dots = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{GLOW}" opacity="{o}"/>'
                   for x, y, r, o in [(612, 52, 7, 0.22), (612, 52, 2.6, 1), (770, 118, 7, 0.22), (770, 118, 2.6, 1)])
    trail = f'<path d="M560 30 C580 36 600 44 612 52" fill="none" stroke="{GLOW}" stroke-width="1.6" opacity="0.6"/>'
    trail += f'<path d="M820 92 C800 104 784 112 770 118" fill="none" stroke="{GLOW}" stroke-width="1.6" opacity="0.6"/>'
    body = (fade + contours(w, h, -1.0, 1.6) + f'<rect width="{w}" height="{h}" fill="url(#s)"/>' + trail + dots
            + text(36, 48, "MY SITE", 12, MUTED, font=MONO, spacing="1.5")
            + text(36, 92, "ioannisantoniadis.github.io", 32, INK, 700)
            + text(36, 124, "background · projects · learning books · papers", 15, MUTED)
            + f'<rect x="682" y="62" width="164" height="44" rx="22" fill="{GLOW}"/>'
            + text(764, 90, "Visit the site →", 15, NIGHT, 600, anchor="middle"))
    return svg(w, h, "Visit my site, ioannisantoniadis.github.io: background, projects, learning books and papers", body)


def button(label: str, icon: str) -> str:
    w, h = round(72 + 8.4 * len(label)), 44  # sized to the label: 14px monospace is about 8.4px a character
    body = (f'<g transform="translate(22 13)" fill="none" stroke="{GLOW}" stroke-width="1.8" stroke-linecap="round" '
            f'stroke-linejoin="round">{icon}</g>' + text(50, 28, label, 14, INK, 500, font=MONO))
    return svg(w, h, label, body, rx=8)


ICONS = {
    "CV": '<path d="M4 1h7l4 4v12H4z"/><path d="M11 1v4h4"/><path d="M7 10h5M7 13h5"/>',
    "LinkedIn": '<rect x="1" y="1" width="16" height="16" rx="3"/><path d="M5 8v5M5 5v.01M9 13V8M9 10.5a2.5 2.5 0 0 1 5 0V13"/>',
    "E-mail": '<rect x="1" y="3" width="16" height="12" rx="2"/><path d="M1.5 4l7.5 6 7.5-6"/>',
}


def study() -> str:
    w, h = 880, 190
    rows = [("#1", "dns_record_lookup", "near-miss", False), ("#2", "ip_geolocate_a", "capable", True),
            ("#3", "whois_registry", "near-miss", False), ("#4", "ip_geolocate_b", "capable", True)]
    mini = ""
    for i, (n, name, kind, ok) in enumerate(rows):
        y = 30 + i * 34
        stroke = LINE if ok else EDGE
        mini += f'<rect x="590" y="{y}" width="256" height="28" rx="5" fill="none" stroke="{stroke}" opacity="{0.9 if ok else 1}"/>'
        mini += text(602, y + 18.5, n, 12, INK if ok else MUTED, font=MONO)
        mini += text(632, y + 18.5, name, 12, INK if ok else MUTED, font=MONO)
        mini += text(836, y + 18.5, kind, 12, LINE if ok else MUTED, font=MONO, anchor="end")
    tag = (f'<rect x="36" y="28" width="86" height="22" rx="4" fill="none" stroke="{GLOW}"/>'
           + text(79, 43.5, "null result", 11.5, GLOW, font=MONO, anchor="middle"))
    body = (tag + text(134, 43.5, "NOVEMBER 2026 · LLM AGENTS · TOOL SELECTION", 11.5, MUTED, font=MONO, spacing="1")
            + text(36, 86, "Does an AI agent pick the first tool it sees?", 24, INK, 700)
            + text(36, 116, "A preregistered test of click models from web search on agents choosing tools", 14.5, MUTED)
            + text(36, 136, "from ranked lists. Run by an AI agent: 26,820 calls, $18.47.", 14.5, MUTED)
            + text(36, 166, "Read the study →", 14, GLOW, 600, font=MONO) + mini)
    return svg(w, h, "Latest study: Does an AI agent pick the first tool it sees? A preregistered null result", body)


BOOKS = [
    ("math-conceptual-map", "25 chapters · mathematics", ["Math Conceptual Map"]),
    ("modern-ai", "18 chapters · modern AI", ["Modern AI Systems", "and Methods"]),
    ("transformer-atlas", "atlas · transformers", ["Transformer Atlas"]),
    ("optimization-lab", "~30 algorithms · optimization", ["Optimization Lab"]),
    ("loss-functions-lab", "derivations · objectives", ["Loss Functions Lab"]),
    ("rl-for-llms", "checked exactly · RL", ["RL for LLMs"]),
]


def book(tag: str, title: list[str]) -> str:
    w, h = 280, 140
    body = text(22, 34, tag, 11.5, MUTED, font=MONO)
    for i, line in enumerate(title):
        body += text(22, 70 + 25 * i, line, 20, INK, 700)
    body += f'<path d="M22 {h - 26}h26" stroke="{LINE}" stroke-width="2" stroke-linecap="round"/>'
    body += text(w - 22, h - 20, "Read →", 13, GLOW, 600, font=MONO, anchor="end")
    return svg(w, h, " ".join(title), body)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    files = {"site.svg": site(), "study.svg": study()}
    files |= {f"btn-{k.lower()}.svg": button(k, v) for k, v in ICONS.items()}
    files |= {f"book-{slug}.svg": book(tag, title) for slug, tag, title in BOOKS}
    for name, content in files.items():
        (OUT / name).write_text(content)
    print(f"wrote {len(files)} cards to {OUT}/")
