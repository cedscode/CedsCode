#!/usr/bin/env python3
"""Build the animated "app" panels used in README.md.

Every SVG replays its animation each time the profile page loads.
Edit the CONTENT section, then run:  python3 scripts/build_svgs.py
"""
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent.parent / "Assets" / "app"

# ───────────────────────────── CONTENT ─────────────────────────────
# (goal, state) where state is "done", "doing" or "next"
GOALS = [
    ("AWS re/Start graduate", "done"),
    ("Linux Foundation: Intro to Linux", "done"),
    ("AWS Certified Cloud Practitioner", "done"),
    ("AWS CloudOps Engineer – Associate", "done"),
    ("HashiCorp Terraform Associate", "doing"),
    ("Microsoft Azure certification", "next"),
]
# ───────────────────────────────────────────────────────────────────

SANS = "-apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"
BG, PANEL, BORDER, BAR = "#0d1117", "#161b22", "#30363d", "#161b22"
TEXT, DIM, FAINT = "#e6edf3", "#8b949e", "#6e7681"
BLUE, GREEN, YELLOW, PURPLE = "#58a6ff", "#3fb950", "#d29922", "#a371f7"
LANG = {"Python": "#3572A5", "HCL": "#844FBA", "Shell": "#89e051", "Java": "#b07219",
        "JavaScript": "#f1e05a", "TypeScript": "#3178c6", "Go": "#00ADD8"}
W = 860


def s(ms):
    return f"{ms / 1000:.2f}s"


def fade_in(ms, dy=8, dur=450):
    """Fade + slide-up for a <g>. The group must start with opacity="0"."""
    return (f'<animate attributeName="opacity" from="0" to="1" begin="{s(ms)}" dur="{s(dur)}" fill="freeze"/>'
            f'<animateTransform attributeName="transform" type="translate" from="0 {dy}" to="0 0" '
            f'begin="{s(ms)}" dur="{s(dur)}" fill="freeze"/>')


def svg(w, h, body, title=None):
    chrome = ""
    if title:
        dots = "".join(f'<circle cx="{22 + i * 20}" cy="18" r="6" fill="{c}"/>'
                       for i, c in enumerate(("#ff5f56", "#ffbd2e", "#27c93f")))
        chrome = (f'<path d="M0.5 36 V10.5 a10 10 0 0 1 10 -10 H{w - 10.5} a10 10 0 0 1 10 10 V36 Z" fill="{BAR}"/>'
                  f'<line x1="0.5" y1="36" x2="{w - 0.5}" y2="36" stroke="{BORDER}"/>{dots}'
                  f'<text x="{w / 2}" y="23" fill="{FAINT}" font-size="13" text-anchor="middle">{escape(title)}</text>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'font-family="{SANS}">\n'
            f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10" fill="{BG}" stroke="{BORDER}"/>\n'
            f'{chrome}\n{body}\n</svg>\n')


# ── panel 2: section header ─────────────────────────────────────────
def section(title, sub):
    body = (f'<g opacity="0">{fade_in(100, 4, 350)}'
            f'<text x="24" y="32" fill="{TEXT}" font-size="17" font-weight="700">{escape(title)}</text>'
            f'<text x="{W - 24}" y="32" fill="{FAINT}" font-size="13" text-anchor="end">{escape(sub)}</text></g>')
    return svg(W, 52, body)


# ── panel 4: goals checklist ────────────────────────────────────────
def goals():
    done = sum(1 for _, st in GOALS if st == "done")
    total = len(GOALS)
    rows = (total + 1) // 2
    h = 96 + rows * 48 + 16
    b = [f'<text x="24" y="38" fill="{TEXT}" font-size="17" font-weight="700">Goals</text>']
    # counter + progress bar
    b.append(f'<text x="{W - 24}" y="38" fill="{DIM}" font-size="13" text-anchor="end">'
             f'{done} of {total} done</text>')
    bar_w = W - 48
    b.append(f'<rect x="24" y="54" width="{bar_w}" height="8" rx="4" fill="{PANEL}" stroke="{BORDER}"/>')
    b.append(f'<rect x="24" y="54" width="0" height="8" rx="4" fill="{GREEN}">'
             f'<animate attributeName="width" from="0" to="{bar_w * done / total:.1f}" begin="0.4s" dur="1.6s" '
             f'calcMode="spline" keySplines="0.2 0.8 0.2 1" keyTimes="0;1" fill="freeze"/></rect>')
    col_w = (W - 48) / 2
    t = 500
    for i, (goal, st) in enumerate(GOALS):
        x = 24 + (i % 2) * (col_w + 6)
        y = 96 + (i // 2) * 48
        g = [f'<rect x="{x}" y="{y}" width="{col_w - 6:.0f}" height="38" rx="8" fill="{PANEL}" stroke="{BORDER}"/>']
        cx, cy = x + 22, y + 19
        if st == "done":
            g.append(f'<circle cx="{cx}" cy="{cy}" r="10" fill="{GREEN}" fill-opacity="0.15" stroke="{GREEN}"/>'
                     f'<path d="M{cx - 5} {cy} l3.5 3.5 l6.5 -7" fill="none" stroke="{GREEN}" stroke-width="2.2" '
                     f'stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="16" stroke-dashoffset="16">'
                     f'<animate attributeName="stroke-dashoffset" from="16" to="0" begin="{s(t + 250)}" '
                     f'dur="0.35s" fill="freeze"/></path>')
            tag, tag_c, txt_c = "done", GREEN, TEXT
        elif st == "doing":
            g.append(f'<circle cx="{cx}" cy="{cy}" r="10" fill="none" stroke="{BORDER}" stroke-width="2"/>'
                     f'<circle cx="{cx}" cy="{cy}" r="10" fill="none" stroke="{YELLOW}" stroke-width="2.2" '
                     f'stroke-dasharray="20 43" stroke-linecap="round">'
                     f'<animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" '
                     f'to="360 {cx} {cy}" dur="1.2s" repeatCount="indefinite"/></circle>')
            tag, tag_c, txt_c = "in progress", YELLOW, TEXT
        else:
            g.append(f'<circle cx="{cx}" cy="{cy}" r="10" fill="none" stroke="{FAINT}" stroke-width="1.5" '
                     f'stroke-dasharray="3 3"/>')
            tag, tag_c, txt_c = "up next", FAINT, DIM
        g.append(f'<text x="{x + 42}" y="{y + 24}" fill="{txt_c}" font-size="13.5">{escape(goal)}</text>')
        tw = len(tag) * 6.6 + 16
        g.append(f'<rect x="{x + col_w - 18 - tw:.0f}" y="{y + 10}" width="{tw:.0f}" height="18" rx="9" '
                 f'fill="{tag_c}" fill-opacity="0.12"/>'
                 f'<text x="{x + col_w - 18 - tw / 2:.0f}" y="{y + 23}" fill="{tag_c}" font-size="11" '
                 f'font-weight="600" text-anchor="middle">{tag}</text>')
        b.append(f'<g opacity="0">{fade_in(t, 8, 350)}{"".join(g)}</g>')
        t += 220
    return svg(W, h, "\n".join(b))


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    files = {"goals.svg": goals(),
             "activity-header.svg": section("Activity", "updated daily")}
    for f, content in files.items():
        (OUT / f).write_text(content, encoding="utf-8")
        print(f"wrote Assets/app/{f}")
