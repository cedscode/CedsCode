#!/usr/bin/env python3
"""Build the animated "app" panels used in README.md.

Every SVG replays its animation each time the profile page loads.
Edit the CONTENT section and push: the hourly workflow in
.github/workflows/profile-card.yml redraws and publishes them. Locally:
    python3 scripts/build_svgs.py dist
"""
import base64
import sys
from pathlib import Path
from xml.sax.saxutils import escape

import snow

ROOT = Path(__file__).resolve().parent.parent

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
]
BADGES = [  # recent badges
    ("AWS_Graduate.png", "AWS re/Start", "Graduate"),
    ("CloudQuestBadge.png", "AWS Skill Builder", "Cloud Quest: Cloud Practitioner"),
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


def fade_in(ms, dy=0, dur=120):
    """Quick pop-in for a <g>, no slide. The group must start with opacity="0"."""
    return f'<animate attributeName="opacity" from="0" to="1" begin="{s(ms)}" dur="{s(dur)}" fill="freeze"/>'


def svg(w, h, body, title=None, seed=1, under=""):
    """under: shapes drawn below the snow, so flakes fall in front of them."""
    chrome = ""
    head = snow.HEAD if snow.active() else 0
    flakes = snow.fall(w, h, 10, seed) if head else ""
    if title:
        dots = "".join(f'<circle cx="{22 + i * 20}" cy="18" r="6" fill="{c}"/>'
                       for i, c in enumerate(("#ff5f56", "#ffbd2e", "#27c93f")))
        chrome = (f'<path d="M0.5 36 V10.5 a10 10 0 0 1 10 -10 H{w - 10.5} a10 10 0 0 1 10 10 V36 Z" fill="{BAR}"/>'
                  f'<line x1="0.5" y1="36" x2="{w - 0.5}" y2="36" stroke="{BORDER}"/>{dots}'
                  f'<text x="{w / 2}" y="23" fill="{FAINT}" font-size="13" text-anchor="middle">{escape(title)}</text>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h + head}" viewBox="0 {-head} {w} {h + head}" '
            f'font-family="{SANS}">\n'
            f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10" fill="{BG}" stroke="{BORDER}"/>\n{under}{flakes}\n'
            f'{chrome}\n{body}\n</svg>\n')


# ── panel 4: goals checklist ────────────────────────────────────────
def goals():
    """Terminal-style todo list, matching the profile.sh card."""
    done = sum(1 for _, st in GOALS if st == "done")
    total = len(GOALS)
    rows = GOALS + ([("", "teaser")] if TEASER else [])
    row_h, top = 34, 104
    h = top + len(rows) * row_h + 6
    cw = 8.4  # monospace char width at 14px
    mono = f'font-family="{MONO}"'
    right = W - 28
    b = [f'<g {mono} font-size="14">',
         f'<text x="28" y="38" fill="{DIM}">$ cat goals.todo</text>',
         f'<text x="{right}" y="38" fill="{DIM}" text-anchor="end">{done}/{total} done</text>']
    # text progress bar that fills block by block
    cells = 40
    filled = round(cells * done / total)
    bx, bw = 40, 6.5  # first block x, block width
    end = bx + cells * (bw + 2)
    b.append(f'<text x="28" y="68" fill="{FAINT}">[</text><text x="{end + 2:.1f}" y="68" fill="{FAINT}">]</text>')
    for i in range(cells):
        on = i < filled
        b.append(f'<rect x="{bx + i * (bw + 2):.1f}" y="57" width="{bw}" height="12" fill="{GREEN if on else BORDER}"'
                 + (f' opacity="0"><set attributeName="opacity" to="1" begin="{s(100 + i * 25)}" fill="freeze"/></rect>'
                    if on else '/>'))
    b.append(f'<text x="{end + 22:.1f}" y="68" fill="{DIM}">{round(100 * done / total)}%</text>')
    b.append(f'<line x1="28" y1="{top - 16}" x2="{right}" y2="{top - 16}" stroke="{BORDER}"/>')

    t = 150
    for i, (goal, st) in enumerate(rows):
        y = top + 8 + i * row_h
        if st == "done":
            box, box_c, label, label_c, txt = "[x]", GREEN, "done", GREEN, TEXT
        elif st == "doing":
            box, box_c, label, label_c, txt = "[~]", YELLOW, "in progress", YELLOW, TEXT
        elif st == "teaser":
            box, box_c, label, label_c, txt = "[?]", PURPLE, "to be revealed", PURPLE, TEXT
        else:
            box, box_c, label, label_c, txt = "[ ]", FAINT, "pending", YELLOW, TEXT
        g = [f'<text x="28" y="{y}" fill="{box_c}" xml:space="preserve">{box}</text>']
        if st == "teaser":
            g.append(f'<text x="{28 + 5 * cw:.1f}" y="{y}" fill="{txt}">{TEASER} goal:</text>')
            x = 28 + (5 + len(TEASER) + 7) * cw
            for n in (7, 11, 5):
                g.append(f'<rect x="{x:.1f}" y="{y - 12}" width="{n * cw:.1f}" height="15" fill="{PURPLE}" '
                         f'fill-opacity="0.35"/>')
                x += (n + 1) * cw
        else:
            g.append(f'<text x="{28 + 5 * cw:.1f}" y="{y}" fill="{txt}">{escape(goal)}</text>')
        g.append(f'<text x="{right}" y="{y}" fill="{label_c}" text-anchor="end">{label}</text>')
        if i < len(rows) - 1:
            g.append(f'<line x1="28" y1="{y + 13}" x2="{right}" y2="{y + 13}" stroke="{BORDER}" '
                     f'stroke-dasharray="2 4"/>')
        b.append(f'<g opacity="0">{fade_in(t)}{"".join(g)}</g>')
        t += 80
    b.append('</g>')
    return svg(W, h, "\n".join(b), seed=20)


# ── panel: achievements (badge images embedded) ─
def badge_panel(heading, sub, items, size=104, seed=30):
    n = len(items)
    col = (W - 48) / n
    top = 62
    h = top + size + 78
    b = [f'<text x="24" y="38" fill="{TEXT}" font-size="17" font-weight="700">{escape(heading)}</text>',
         f'<text x="{W - 24}" y="38" fill="{DIM}" font-size="13" text-anchor="end">{escape(sub)}</text>']
    boxes = ""
    for i, (img, kicker, title) in enumerate(items):
        data = base64.b64encode((ROOT / "Assets" / img).read_bytes()).decode()
        x = 24 + i * col
        cx = x + col / 2
        ix = cx - size / 2
        t = 150 + i * 80
        boxes += (f'<rect x="{x + 4:.1f}" y="54" width="{col - 8:.1f}" height="{h - 70}" rx="10" fill="{PANEL}" '
                  f'stroke="{BORDER}"/>')
        g = [f'<image href="data:image/png;base64,{data}" x="{ix:.1f}" y="{top}" width="{size}" height="{size}"/>',
             f'<text x="{cx:.1f}" y="{top + size + 26}" fill="{FAINT}" font-size="11" font-weight="700" '
             f'letter-spacing="1.2" text-anchor="middle">{escape(kicker.upper())}</text>',
             f'<text x="{cx:.1f}" y="{top + size + 46}" fill="{TEXT}" font-size="14.5" font-weight="700" '
             f'text-anchor="middle">{escape(title)}</text>']
        if snow.active():
            g.append(snow.pile(x + 9, x + col - 9, 54.5, 7, seed + 5 + i))
        b.append(f'<g opacity="0">{fade_in(t)}{"".join(g)}</g>')
    return svg(W, h, "\n".join(b), seed=seed, under=boxes)


if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "dist")
    out.mkdir(parents=True, exist_ok=True)
    files = {"goals.svg": goals(),
             "achievements.svg": badge_panel("Achievements", f"{len(ACHIEVEMENTS)} certifications", ACHIEVEMENTS),
             "badges.svg": badge_panel("Recent badges", f"{len(BADGES)} recent", BADGES, size=92, seed=40)}
    for f, content in files.items():
        (out / f).write_text(content, encoding="utf-8")
        print(f"wrote {out / f}")
