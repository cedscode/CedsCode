#!/usr/bin/env python3
"""Build the animated "app" panels used in README.md.

Every SVG replays its animation each time the profile page loads.
Edit the CONTENT section, then run:  python3 scripts/build_svgs.py
"""
import base64
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "Assets" / "app"

# ───────────────────────────── CONTENT ─────────────────────────────
# Goals start with an action verb. state: "done", "doing" or "pending"
GOALS = [
    ("Get AWS CloudOps certified", "done"),
    ("Master Terraform", "pending"),
    ("Master Bash", "pending"),
    ("Master Kubernetes", "pending"),
]
TEASER = "2027"  # next year's goal, shown redacted as "to be revealed"

# (badge image in Assets/, small caps line, title)
ACHIEVEMENTS = [
    ("AWS_Cloudops.png", "AWS Certified", "CloudOps Engineer – Associate"),
    ("Cloud_Practitioner.png", "AWS Certified", "Cloud Practitioner"),
    ("AWS_Graduate.png", "AWS re/Start", "Graduate"),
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


# ── panel 4: goals checklist ────────────────────────────────────────
def goals():
    done = sum(1 for _, st in GOALS if st == "done")
    total = len(GOALS)
    rows = (total + 1) // 2
    h = 96 + (rows + (1 if TEASER else 0)) * 48 + 16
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
            g.append(f'<circle cx="{cx}" cy="{cy}" r="10" fill="none" stroke="{YELLOW}" stroke-width="1.5" '
                     f'stroke-dasharray="3 3"><animateTransform attributeName="transform" type="rotate" '
                     f'from="0 {cx} {cy}" to="360 {cx} {cy}" dur="8s" repeatCount="indefinite"/></circle>')
            tag, tag_c, txt_c = "pending", YELLOW, TEXT
        g.append(f'<text x="{x + 42}" y="{y + 24}" fill="{txt_c}" font-size="13.5">{escape(goal)}</text>')
        tw = len(tag) * 6.6 + 16
        g.append(f'<rect x="{x + col_w - 18 - tw:.0f}" y="{y + 10}" width="{tw:.0f}" height="18" rx="9" '
                 f'fill="{tag_c}" fill-opacity="0.12"/>'
                 f'<text x="{x + col_w - 18 - tw / 2:.0f}" y="{y + 23}" fill="{tag_c}" font-size="11" '
                 f'font-weight="600" text-anchor="middle">{tag}</text>')
        b.append(f'<g opacity="0">{fade_in(t, 8, 350)}{"".join(g)}</g>')
        t += 220
    if TEASER:
        x, y, w = 24, 96 + rows * 48, W - 48
        cx, cy = x + 22, y + 19
        g = [f'<rect x="{x}" y="{y}" width="{w}" height="38" rx="8" fill="{PURPLE}" fill-opacity="0.06" '
             f'stroke="{PURPLE}" stroke-opacity="0.6" stroke-dasharray="5 4"/>',
             # padlock
             f'<rect x="{cx - 7}" y="{cy - 2}" width="14" height="11" rx="2" fill="{PURPLE}"/>'
             f'<path d="M{cx - 4.5} {cy - 2} v-3.5 a4.5 4.5 0 0 1 9 0 v3.5" fill="none" stroke="{PURPLE}" '
             f'stroke-width="2"/>',
             f'<text x="{x + 42}" y="{y + 24}" fill="{TEXT}" font-size="13.5">{TEASER} goal:</text>',
             f'<defs><linearGradient id="shimmer" x1="0" x2="1">'
             f'<stop offset="0" stop-color="{BORDER}"/><stop offset="0.5" stop-color="{PURPLE}" stop-opacity="0.7"/>'
             f'<stop offset="1" stop-color="{BORDER}"/>'
             f'<animateTransform attributeName="gradientTransform" type="translate" from="-1 0" to="1 0" '
             f'dur="2.2s" repeatCount="indefinite"/></linearGradient></defs>']
        for bx, bw in ((x + 128, 92), (x + 228, 140), (x + 376, 64)):
            g.append(f'<rect x="{bx}" y="{y + 13}" width="{bw}" height="12" rx="3" fill="url(#shimmer)"/>')
        tag = f"to be revealed · {TEASER}"
        tw = len(tag) * 6.6 + 16
        g.append(f'<rect x="{x + w - 12 - tw:.0f}" y="{y + 10}" width="{tw:.0f}" height="18" rx="9" '
                 f'fill="{PURPLE}" fill-opacity="0.15"/>'
                 f'<text x="{x + w - 12 - tw / 2:.0f}" y="{y + 23}" fill="{PURPLE}" font-size="11" '
                 f'font-weight="600" text-anchor="middle">{escape(tag)}</text>')
        b.append(f'<g opacity="0">{fade_in(t + 200, 8, 450)}{"".join(g)}</g>')
    return svg(W, h, "\n".join(b))


# ── panel: achievements (badge images embedded, with a shine sweep) ─
def achievements():
    n = len(ACHIEVEMENTS)
    col = (W - 48) / n
    size, top = 104, 62
    h = top + size + 78
    b = [f'<text x="24" y="38" fill="{TEXT}" font-size="17" font-weight="700">Achievements</text>',
         f'<text x="{W - 24}" y="38" fill="{DIM}" font-size="13" text-anchor="end">{n} earned</text>',
         f'<defs><linearGradient id="shine" x1="0" y1="0" x2="1" y2="1">'
         f'<stop offset="0.35" stop-color="#fff" stop-opacity="0"/>'
         f'<stop offset="0.5" stop-color="#fff" stop-opacity="0.55"/>'
         f'<stop offset="0.65" stop-color="#fff" stop-opacity="0"/></linearGradient></defs>']
    for i, (img, kicker, title) in enumerate(ACHIEVEMENTS):
        data = base64.b64encode((ROOT / "Assets" / img).read_bytes()).decode()
        x = 24 + i * col
        cx = x + col / 2
        ix = cx - size / 2
        t = 300 + i * 250
        g = [f'<rect x="{x + 4:.1f}" y="54" width="{col - 8:.1f}" height="{h - 70}" rx="10" fill="{PANEL}" '
             f'stroke="{BORDER}"/>',
             f'<defs><image id="img{i}" href="data:image/png;base64,{data}" '
             f'x="{ix:.1f}" y="{top}" width="{size}" height="{size}"/>'
             f'<mask id="m{i}" style="mask-type:alpha"><use href="#img{i}"/></mask></defs>',
             f'<use href="#img{i}"/>',
             f'<g mask="url(#m{i})"><rect x="{ix - size:.1f}" y="{top}" width="{size}" height="{size}" fill="url(#shine)">'
             f'<animate attributeName="x" values="{ix - size:.1f};{ix + size:.1f};{ix + size:.1f}" '
             f'keyTimes="0;0.25;1" dur="5s" begin="{s(t + 600)}" repeatCount="indefinite"/></rect></g>',
             f'<text x="{cx:.1f}" y="{top + size + 26}" fill="{FAINT}" font-size="11" font-weight="700" '
             f'letter-spacing="1.2" text-anchor="middle">{escape(kicker.upper())}</text>',
             f'<text x="{cx:.1f}" y="{top + size + 46}" fill="{TEXT}" font-size="14.5" font-weight="700" '
             f'text-anchor="middle">{escape(title)}</text>']
        b.append(f'<g opacity="0">{fade_in(t, 10, 450)}{"".join(g)}</g>')
    return svg(W, h, "\n".join(b))


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    files = {"goals.svg": goals(), "achievements.svg": achievements()}
    for f, content in files.items():
        (OUT / f).write_text(content, encoding="utf-8")
        print(f"wrote Assets/app/{f}")
