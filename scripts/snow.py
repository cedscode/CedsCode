"""Seasonal snow shared by the profile card and the README panels.

Flakes fall behind the text and snow piles up on card edges.
"""
import math
import os
import random
from datetime import datetime
from zoneinfo import ZoneInfo

MONTHS = (12, 1)  # snow falls in these months; () turns it off
HEAD = 28  # extra room above a card for the snow sitting on its top edge
WHITE, SHADE = "#f0f6fc", "#afb8c1"  # the shade keeps snow visible on light pages


def active(now=None):
    now = now or datetime.now(ZoneInfo(os.environ.get("CARD_TZ", "Asia/Manila")))
    return now.month in MONTHS


def pile(x1, x2, y, height, seed):
    """A lumpy drift resting on the edge y, from x1 to x2. Grows for 2 minutes, fast at first."""
    rng = random.Random(seed)
    waves = [(rng.uniform(0.5, 1), rng.uniform(lo, hi), rng.uniform(0, math.tau))
             for lo, hi in ((90, 160), (35, 60), (16, 26))]
    total = sum(a for a, _, _ in waves)
    n = max(8, round((x2 - x1) / 9))
    pts = []
    for i in range(n + 1):
        x = x1 + (x2 - x1) * i / n
        lump = sum(a * math.sin(math.tau * x / length + p) for a, length, p in waves) / total
        taper = min(1, min(x - x1, x2 - x) / 24) ** 0.6  # thin out at both ends
        pts.append((x, -height * (0.6 + 0.4 * lump) * taper))
    curve = "".join(f"Q{ax:.1f} {ay:.1f} {(ax + bx) / 2:.1f} {(ay + by) / 2:.1f}"
                    for (ax, ay), (bx, by) in zip(pts, pts[1:]))
    return (f'<g transform="translate(0 {y})"><path d="M{x1:.1f} 1V0{curve}L{x2:.1f} 0V1Z" fill="{WHITE}" '
            f'stroke="{SHADE}" stroke-width="0.6"><animateTransform attributeName="transform" type="scale" '
            f'values="1 0.12;1 0.5;1 1" keyTimes="0;0.2;1" dur="120s" fill="freeze"/></path></g>')


def fall(w, h, rx, seed):
    """Flakes in three depths, plus drifts on the top edge and along the floor of a w x h card."""
    rng = random.Random(seed)
    size = w * h / (820 * 410)  # same density and speed on every card
    top, span = -HEAD - 4, h + HEAD + 8
    flakes = []
    # (count, radius, opacity, seconds to fall 410px, sway in px): far, middle, near
    for count, radius, opacity, secs, sway in ((26, 1.0, 0.35, 17, 6), (16, 1.6, 0.5, 12, 11), (9, 2.4, 0.65, 9, 16)):
        for _ in range(round(count * size)):
            x, dur = rng.uniform(0, w), secs * span / 410 * rng.uniform(0.85, 1.2)
            side = rng.choice((-1, 1)) * sway
            path = ";".join(f"{x + dx * side:.1f} {top + span * i / 4:.1f}" for i, dx in enumerate((0, 1, 0, -1, 0)))
            # negative begin: it is already snowing when the image loads
            flakes.append(f'<circle r="{radius}" fill="#fff" fill-opacity="{opacity}">'
                          f'<animateTransform attributeName="transform" type="translate" values="{path}" '
                          f'dur="{dur:.2f}s" begin="-{rng.uniform(0, dur):.2f}s" repeatCount="indefinite"/></circle>')
    return ('<style>@media (prefers-reduced-motion: reduce){.snow{display:none}}</style>'
            f'<clipPath id="snow"><path d="M1 {-HEAD}H{w - 1}V{h - rx}a{rx - 1} {rx - 1} 0 0 1 {1 - rx} {rx - 1}'
            f'H{rx}a{rx - 1} {rx - 1} 0 0 1 {1 - rx} {1 - rx}Z"/></clipPath>'
            f'<g clip-path="url(#snow)"><g class="snow">{"".join(flakes)}</g>{pile(-20, w + 20, h - 1, 14, seed + 1)}</g>'
            + pile(rx * 0.5, w - rx * 0.5, 1, 25, seed + 2))
