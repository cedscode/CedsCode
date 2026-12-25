"""Seasonal themes shared by the profile card and the README panels.

A theme is a backdrop drawn behind the text, plus a costume and a quip for the
server-bot. The hourly workflow picks one by date, so themes switch themselves.
Preview any of them locally: CARD_THEME=halloween python3 scripts/build_svgs.py dist
"""
import math
import os
import random
from datetime import date, datetime, timedelta
from typing import Callable, NamedTuple, Optional
from zoneinfo import ZoneInfo

import snow

HEAD = snow.HEAD  # extra room above a card for whatever sits on its top edge
LOOP = 'repeatCount="indefinite"'
STILL = '<style>@media (prefers-reduced-motion: reduce){.fx{display:none}}</style>'
RED, GOLD, INK = "#da3633", "#f2cc60", "#0d1117"

# Lunar New Year moves every year, add more dates as needed
LUNAR_NEW_YEAR = [date(2027, 2, 6), date(2028, 1, 26), date(2029, 2, 13), date(2030, 2, 3),
                  date(2031, 1, 23), date(2032, 2, 11), date(2033, 1, 31), date(2034, 2, 19), date(2035, 2, 8)]


def clip(w, h, rx, head=0):
    """Clip to the card, optionally open at the top by head px."""
    r = rx - 1
    top = (f"M1 {-head}H{w - 1}" if head else f"M1 {rx}a{r} {r} 0 0 1 {r} {-r}H{w - rx}a{r} {r} 0 0 1 {r} {r}")
    return (f'<clipPath id="card"><path d="{top}V{h - rx}a{r} {r} 0 0 1 {-r} {r}H{rx}a{r} {r} 0 0 1 {-r} {-r}Z"/>'
            f'</clipPath>')


# ── backdrops: (w, h, corner radius, seed) -> svg ───────────────────
def fireworks(w, h, rx, seed, colors):
    """Rockets that burst at a new spot each time. Reseeded hourly, so no two hours match."""
    rng = random.Random(f"{seed}-{datetime.now():%Y%m%d%H}")
    shells, spots = [], 6
    for i in range(max(4, round(6 * w * h / (820 * 410)))):
        dur = rng.uniform(4.5, 8)
        begin = f'begin="-{rng.uniform(0, dur * spots):.2f}s" {LOOP}'
        one = f'dur="{dur:.2f}s" {begin}'
        places = ";".join(f"{rng.uniform(0.05, 0.95) * w:.0f} {rng.uniform(0.04, 0.6) * h:.0f}" for _ in range(spots))
        color, core = colors[i % len(colors)], colors[(i + 1) % len(colors)]
        size, n = rng.uniform(34, 62), rng.choice((12, 14, 16))
        sparks = ""
        for r1, r2, c, turn in ((0.68, 1, color, 0), (0.34, 0.52, core, 0.5)):
            d = "".join(f"M{size * r1 * math.cos(a):.1f} {size * r1 * math.sin(a):.1f}"
                        f"L{size * r2 * math.cos(a):.1f} {size * r2 * math.sin(a):.1f}"
                        for a in (math.tau * (k + turn) / n for k in range(n)))
            sparks += f'<path d="{d}" stroke="{c}" stroke-width="2.4" stroke-linecap="round"/>'
        shells.append(
            f'<g><animateTransform attributeName="transform" type="translate" calcMode="discrete" values="{places}" '
            f'dur="{dur * spots:.2f}s" {begin}/>'
            # rocket climbs, then the burst opens, sags and fades
            f'<path d="M0 0V12" stroke="{color}" stroke-width="2" stroke-linecap="round" opacity="0">'
            f'<animate attributeName="opacity" values="0.8;0.8;0;0" keyTimes="0;0.19;0.2;1" {one}/>'
            f'<animateTransform attributeName="transform" type="translate" values="0 {h * 0.6:.0f};0 0;0 0" '
            f'keyTimes="0;0.2;1" calcMode="spline" keySplines="0.2 0.6 0.4 1;0 0 1 1" {one}/></path>'
            f'<g opacity="0"><animate attributeName="opacity" values="0;0;0.85;0.7;0;0" '
            f'keyTimes="0;0.2;0.21;0.35;0.55;1" {one}/>'
            f'<animateTransform attributeName="transform" type="translate" values="0 0;0 0;0 14;0 14" '
            f'keyTimes="0;0.3;0.55;1" {one}/>'
            f'<g><animateTransform attributeName="transform" type="scale" values="0.05;0.05;1;1.08;1.08" '
            f'keyTimes="0;0.2;0.36;0.55;1" calcMode="spline" '
            f'keySplines="0 0 1 1;0.1 0.7 0.3 1;0 0 1 1;0 0 1 1" {one}/>{sparks}</g></g></g>')
    return (f'{STILL}{clip(w, h, rx, HEAD)}<g clip-path="url(#card)" fill="none">'
            f'<g class="fx">{"".join(shells)}</g></g>')


def new_year(w, h, rx, seed):
    return fireworks(w, h, rx, seed, ("#58a6ff", GOLD, "#db61a2", "#3fb950", "#a371f7"))


def lunar(w, h, rx, seed):
    """Red and gold fireworks, lanterns swinging from the top edge."""
    out = [fireworks(w, h, rx, seed, (RED, GOLD, "#ff7b72", "#ffa657"))]
    for i, x in enumerate((0.27, 0.36, 0.63, 0.72)):
        out.append(
            f'<g transform="translate({x * w:.0f} 0)"><g><animateTransform attributeName="transform" type="rotate" '
            f'values="-6;6;-6" dur="{3.4 + i * 0.3:.1f}s" calcMode="spline" keyTimes="0;0.5;1" '
            f'keySplines="0.4 0 0.6 1;0.4 0 0.6 1" {LOOP}/>'
            f'<path d="M0 0V9M0 29V41M-3 29V37M3 29V37" stroke="{GOLD}" stroke-width="1.2"/>'
            f'<ellipse cy="19" rx="12" ry="9" fill="{RED}"/>'
            f'<path d="M0 10V28M-6 11.5Q-10 19 -6 26.5M6 11.5Q10 19 6 26.5" fill="none" stroke="{GOLD}" '
            f'stroke-opacity="0.6"/>'
            f'<path d="M-6 8.5H6V11H-6ZM-6 27H6V29.5H-6Z" fill="{GOLD}"/></g></g>')
    return "".join(out)


def pumpkin(size):
    """Jack-o'-lantern standing on 0,0, about size px tall."""
    return (f'<g transform="scale({size / 24:.2f})"><path d="M-1 -20Q-1 -25 4 -25" fill="none" stroke="#3fb950" '
            f'stroke-width="3" stroke-linecap="round"/>'
            f'<ellipse cx="-8" cy="-10" rx="7.5" ry="10" fill="#c4620b"/><ellipse cx="8" cy="-10" rx="7.5" ry="10" '
            f'fill="#c4620b"/><ellipse cy="-10.5" rx="8.5" ry="10.5" fill="#f0883e"/>'
            f'<path d="M-9 -11L-6 -16L-3 -11ZM3 -11L6 -16L9 -11ZM-9 -8L-5 -6L-2 -8L0 -6L2 -8L5 -6L9 -8Q6 -2 0 -2'
            f'Q-6 -2 -9 -8Z" fill="{GOLD}"><animate attributeName="fill-opacity" values="1;0.65;0.95;0.7;1" '
            f'dur="2.6s" {LOOP}/></path></g>')


def web(x, y, sx, sy, size):
    """Quarter spiderweb in a corner; sx, sy point into the card."""
    spokes = [math.pi / 2 * k / 5 for k in range(6)]
    d = "".join(f"M0 0L{size * math.cos(a):.1f} {size * math.sin(a):.1f}" for a in spokes)
    for ring in (0.25, 0.45, 0.67, 0.9):
        r = size * ring
        d += f"M{r:.1f} 0" + "".join(  # each thread sags toward the corner
            f"Q{r * 0.84 * math.cos((a + b) / 2):.1f} {r * 0.84 * math.sin((a + b) / 2):.1f} "
            f"{r * math.cos(b):.1f} {r * math.sin(b):.1f}" for a, b in zip(spokes, spokes[1:]))
    return f'<path transform="translate({x} {y}) scale({sx} {sy})" d="{d}"/>'


def halloween(w, h, rx, seed):
    """Webs in the corners, a dangling spider, pumpkins on the top edge and behind the text."""
    rng = random.Random(seed)
    webs = web(0, 0, 1, 1, 120) + web(w, 0, -1, 1, 145) + web(0, h, 1, -1, 90) + web(w, h, -1, -1, 110)
    cols, rows = max(4, round(w / 130)), max(1, round(h / 110))
    patch = "".join(
        f'<g transform="translate({(c + rng.uniform(0.25, 0.75)) * w / cols:.0f} '
        f'{(r + rng.uniform(0.45, 0.9)) * h / rows:.0f}) rotate({rng.uniform(-18, 18):.0f})">'
        f'{pumpkin(rng.uniform(20, 36))}</g>' for r in range(rows) for c in range(cols))
    spider = (f'<g transform="translate({w * 0.34:.0f} 0)"><g><animateTransform attributeName="transform" '
              f'type="translate" values="0 -48;0 0;0 0;0 -30;0 -48" keyTimes="0;0.3;0.6;0.75;1" dur="11s" {LOOP}/>'
              f'<path d="M0 -40V40" stroke="#8b949e"/><path d="M0 44L-9 38L-12 43M0 45L-10 45L-12 51M0 44L9 38L12 43'
              f'M0 45L10 45L12 51" fill="none" stroke="#c9d1d9" stroke-width="1.3"/>'
              f'<circle cy="45" r="5" fill="#c9d1d9"/><path d="M-2 45h0M2 45h0" stroke="{RED}" stroke-width="2" '
              f'stroke-linecap="round"/></g></g>')
    edge, x = [], rng.uniform(26, 50)
    while x < w - 24:
        edge.append(f'<g transform="translate({x:.0f} 1.5)">{pumpkin(rng.uniform(15, 25))}</g>')
        x += rng.choice((26, 60, 85, 110))
    return (f'{clip(w, h, rx)}<g clip-path="url(#card)"><g opacity="0.2">{patch}</g>'
            f'<g fill="none" stroke="#c9d1d9" stroke-opacity="0.45">{webs}</g>{spider}</g>{"".join(edge)}')


def drift(w, h, rx, seed, shapes, count, secs, up=False):
    """Shapes drifting down (or up) the card behind the text, swaying and tilting."""
    rng = random.Random(seed)
    ends = (-HEAD - 30, h + 30)
    a, b = reversed(ends) if up else ends
    out, n = [], max(5, round(count * w * h / (820 * 410)))
    for i in range(n):
        x, sway = (i + rng.uniform(0.2, 0.8)) * w / n, rng.choice((-14, 14))  # one column each, so no clumps
        dur = secs * (h + HEAD) / 410 * rng.uniform(0.8, 1.3)
        path = ";".join(f"{x + d * sway:.0f} {a + (b - a) * k / 4:.0f}" for k, d in enumerate((0, 1, 0, -1, 0)))
        out.append(f'<g><animateTransform attributeName="transform" type="translate" values="{path}" dur="{dur:.1f}s" '
                   f'begin="-{rng.uniform(0, dur):.1f}s" {LOOP}/><g opacity="{rng.uniform(0.3, 0.55):.2f}" '
                   f'transform="rotate({rng.uniform(-22, 22):.0f}) scale({rng.uniform(0.7, 1.3):.2f})">'
                   f'{shapes[i % len(shapes)]}</g></g>')
    return (f'{STILL}{clip(w, h, rx, HEAD)}<g clip-path="url(#card)"><g class="fx">{"".join(out)}</g></g>')


def heart(color):
    """Heart about 20px wide, centred on 0,0."""
    return f'<path d="M0 9C-14 -1 -10 -9 -5 -9C-2 -9 0 -7 0 -5C0 -7 2 -9 5 -9C10 -9 14 -1 0 9Z" fill="{color}"/>'


def valentines(w, h, rx, seed):
    return drift(w, h, rx, seed, [heart(c) for c in ("#db61a2", RED, "#ff7b72")], 20, 15, up=True)


def blue_screen(w, h, rx, seed):
    """Fake crash: the card turns blue, with a huge sad face and glitch bars."""
    rng = random.Random(seed)
    bars = "".join(
        f'<rect x="{rng.uniform(-0.1, 0.7) * w:.0f}" y="{rng.uniform(0.1, 0.95) * h:.0f}" '
        f'width="{rng.uniform(0.15, 0.4) * w:.0f}" height="{rng.choice((2, 3, 6))}" fill="{c}" opacity="0">'
        f'<animate attributeName="opacity" values="0;0.4;0;0.25;0;0" keyTimes="0;0.02;0.05;0.07;0.1;1" '
        f'calcMode="discrete" dur="{rng.uniform(5, 9):.1f}s" begin="{rng.uniform(0, 5):.1f}s" {LOOP}/></rect>'
        for c in ("#58a6ff", "#fff", "#db61a2") * 3)
    return (f'{STILL}{clip(w, h, rx)}<g clip-path="url(#card)"><rect width="{w}" height="{h}" fill="#0a2360"/>'
            f'<text x="{w * 0.5:.0f}" y="{h * 0.72:.0f}" font-size="{h * 0.6:.0f}" fill="#fff" fill-opacity="0.07" '
            f'text-anchor="middle">:(</text><g class="fx">{bars}</g></g>')


def ph_sun(r):
    """Eight-rayed sun of the Philippine flag, radius r."""
    ray = "M-0.6 -4.5L0 -12L0.6 -4.5ZM-1.6 -4.3L-1.7 -10L-0.6 -4.5ZM1.6 -4.3L1.7 -10L0.6 -4.5Z"  # triple spike
    rays = "".join(f'<path d="{ray}" transform="rotate({45 * k})"/>' for k in range(8))
    return f'<g fill="{GOLD}" transform="scale({r / 12:.2f})"><circle r="5"/>{rays}</g>'


def star(r):
    radii = [r, r * 0.4] * 5
    pts = " ".join(f"{q * math.sin(math.pi * k / 5):.1f},{-q * math.cos(math.pi * k / 5):.1f}"
                   for k, q in enumerate(radii))
    return f'<polygon points="{pts}" fill="{GOLD}"/>'


def independence(w, h, rx, seed):
    """Slow sun and three stars behind the text, bunting along the top edge."""
    sun = (f'<g transform="translate({w * 0.45:.0f} {h * 0.55:.0f})" opacity="0.13"><g><animateTransform '
           f'attributeName="transform" type="rotate" from="0" to="360" dur="90s" {LOOP}/>{ph_sun(h * 0.42)}</g></g>')
    stars = "".join(
        f'<g transform="translate({x * w:.0f} {y * h:.0f})" opacity="0.4">{star(13)}<animate attributeName="opacity" '
        f'values="0.4;0.15;0.4" dur="{3 + i * 0.7:.1f}s" {LOOP}/></g>'
        for i, (x, y) in enumerate(((0.04, 0.9), (0.58, 0.24), (0.96, 0.9))))
    spans = round(w / 140)
    step, flags, rope = (w - 2 * rx) / spans, "", f"M{rx} -24"
    for i in range(spans):
        x0 = rx + i * step
        rope += f"Q{x0 + step / 2:.1f} -12 {x0 + step:.1f} -24"
        for k in range(5):
            u = (k + 0.5) / 5
            x, y = x0 + u * step, -24 + 24 * u * (1 - u)
            color = ("#1f6feb", GOLD, RED)[(i * 5 + k) % 3]
            flags += f'<path d="M{x - 8:.1f} {y:.1f}h16l-8 15Z" fill="{color}"/>'
    return (f'{clip(w, h, rx)}<g clip-path="url(#card)">{sun}{stars}</g>{flags}'
            f'<path d="{rope}" fill="none" stroke="#8b949e" stroke-width="1.2"/>')


def sysadmin(w, h, rx, seed):
    """Falling coffee cups and network cables."""
    cup = ('<path d="M9 -5Q17 -5 16 1Q15 6 8 5" fill="none" stroke="#e6edf3" stroke-width="2.2"/>'
           '<path d="M-10 -8H10L8 9Q7.5 11 5 11H-5Q-7.5 11 -8 9Z" fill="#e6edf3"/>'
           '<ellipse cy="-8" rx="10" ry="2.6" fill="#6f4518"/><path d="M-4 -13q-3 -3 0 -6t0 -6M4 -13q-3 -3 0 -6t0 -6" '
           'fill="none" stroke="#8b949e" stroke-width="1.4" stroke-linecap="round"/>')

    def cable(c):
        return (f'<path d="M0 -4C0 -18 -20 -12 -14 -24S10 -26 4 -40" fill="none" stroke="{c}" stroke-width="3" '
                f'stroke-linecap="round"/><path d="M-6 -4H6V10H-6Z" fill="#c9d1d9"/>'
                f'<path d="M-3.5 5V10M-1 5V10M1.5 5V10M4 5V10" stroke="#d29922" stroke-width="1.2"/>')
    return drift(w, h, rx, seed, [cup, cable("#58a6ff"), cup, cable("#3fb950")], 16, 18)


# ── costumes: (cx) -> svg. The bot's screen is 80 x 54, from y 122 to 176 ──
def santa_hat(cx):
    """Tilted hat, tip flopping to the left."""
    return (f'<g transform="translate({cx - 27} 122) rotate(-20)">'
            f'<path d="M15 -3C13 -17 4 -26 -7 -25C-17 -24 -23 -18 -25 -9C-20 -14 -15 -13 -15 -3Z" fill="{RED}"/>'
            f'<rect x="-18" y="-6" width="36" height="9" rx="4.5" fill="{snow.WHITE}"/>'
            f'<circle cx="-25" cy="-7" r="4.5" fill="{snow.WHITE}"/></g>')


def trumpet(cx):
    """New Year trumpet at the mouth, tooting every few seconds."""
    beat = f'dur="2.4s" {LOOP}'
    notes = "".join(
        f'<text x="{x}" y="{y}" fill="{c}" font-size="15" opacity="0">♪<animate attributeName="opacity" '
        f'values="0;0;1;0;0" keyTimes="0;{a};{a + 0.12:.2f};{a + 0.45:.2f};1" {beat}/><animateTransform '
        f'attributeName="transform" type="translate" values="0 0;0 0;8 -14;8 -14" '
        f'keyTimes="0;{a};{a + 0.45:.2f};1" {beat}/></text>'
        for x, y, c, a in ((68, -14, "#db61a2", 0.08), (76, 4, "#58a6ff", 0.3)))
    return (f'<g transform="translate({cx} 163)"><circle r="4" fill="{INK}" stroke="#e6edf3" stroke-width="2"/>'
            f'<g transform="rotate(-14)"><g><animateTransform attributeName="transform" type="scale" '
            f'values="1;1.1;1;1.1;1;1" keyTimes="0;0.1;0.25;0.35;0.5;1" {beat}/>'
            f'<path d="M3 -2.5H30Q48 -3 58 -15V15Q48 3 30 2.5H3Z" fill="{GOLD}"/>'
            f'<path d="M14 2.5V9Q14 12 17 12H31Q34 12 34 9V2.5M20 -2.5V-7M25 -2.5V-7M30 -2.5V-7" fill="none" '
            f'stroke="#d29922" stroke-width="2.5" stroke-linecap="round"/>'
            f'<ellipse cx="58" rx="4" ry="15" fill="#9e6a03" stroke="{GOLD}" stroke-width="1.5"/></g></g>{notes}</g>')


def dragon_mask(cx):
    """Lion-dance style dragon head over the whole screen, with a snapping jaw."""
    half = (f'<path d="M12 -30Q18 -48 34 -50Q28 -42 27 -28Z" fill="{GOLD}"/>'  # horn
            f'<path d="M38 -20L56 -30L49 -14L60 -8L48 -2L56 10L40 10Z" fill="#3fb950"/>'  # mane
            f'<path d="M5 -17Q18 -31 34 -19L31 -13Q18 -21 7 -11Z" fill="{GOLD}"/>'  # brow
            f'<circle cx="19" cy="-8" r="8.5" fill="#fff"/><circle cx="17" cy="-7" r="4" fill="{INK}">'
            f'<animate attributeName="r" values="4;4;0.6;4;4" keyTimes="0;0.9;0.94;0.98;1" dur="4s" {LOOP}/></circle>'
            f'<circle cx="7" cy="7" r="2.6" fill="{INK}"/>'
            f'<path d="M22 9Q44 6 52 24" fill="none" stroke="{GOLD}" stroke-width="2.2" stroke-linecap="round">'
            f'<animate attributeName="d" values="M22 9Q44 6 52 24;M22 9Q46 12 58 17;M22 9Q44 6 52 24" dur="2.8s" '
            f'{LOOP}/></path>')
    jaw = (f'<g><animateTransform attributeName="transform" type="translate" values="0 -5;0 -5;0 0;0 -5;0 0;0 -5" '
           f'keyTimes="0;0.6;0.68;0.76;0.84;1" dur="3.2s" {LOOP}/>'
           f'<path d="M-24 12H24V22Q14 31 0 31Q-14 31 -24 22Z" fill="#8e1519"/>'
           f'<path d="M-10 20Q0 14 10 20L8 26H-8Z" fill="#ff7b72"/>'
           f'<path d="M-14 31Q0 27 14 31L7 34L0 40L-7 34Z" fill="{GOLD}"/></g>')
    return (f'<g transform="translate({cx} 149)">{jaw}'
            f'<path d="M-42 -14Q-40 -34 0 -34Q40 -34 42 -14Q42 6 28 13Q14 18 0 16Q-14 18 -28 13Q-42 6 -42 -14Z" '
            f'fill="{RED}"/><path d="M-22 14L-18 21L-14 15L-6 16L-3 21L0 16L3 21L6 16L14 15L18 21L22 14Z" fill="#fff"/>'
            f'<ellipse cy="6" rx="14" ry="8" fill="#ff7b72"/>{half}<g transform="scale(-1 1)">{half}</g>'
            f'<path d="M0 -32L6 -24L0 -16L-6 -24Z" fill="{GOLD}"/></g>')


def skull(cx):
    """Skull filling the screen, embers glowing in the sockets."""
    eyes = "".join(
        f'<ellipse cx="{x}" cy="-6" rx="6.5" ry="7" fill="{INK}"/><circle cx="{x}" cy="-5" r="2.6" fill="#f0883e">'
        f'<animate attributeName="opacity" values="1;0.35;1;0.1;1" keyTimes="0;0.4;0.8;0.9;1" dur="4s" {LOOP}/></circle>'
        for x in (-9, 9))
    return (f'<g transform="translate({cx} 149)"><path d="M0 -24C-15 -24 -23 -16 -23 -5C-23 2 -20 7 -14 9V19'
            f'Q-14 22 -11 22H11Q14 22 14 19V9C20 7 23 2 23 -5C23 -16 15 -24 0 -24Z" fill="#e6edf3"/>{eyes}'
            f'<path d="M0 2L-3.5 8H3.5Z" fill="{INK}"/><path d="M-8 13V22M-2.7 13V22M2.7 13V22M8 13V22" '
            f'stroke="{INK}" stroke-width="1.6"/></g>')


def heart_eyes(cx):
    eyes = "".join(f'<g transform="translate({cx + x} 145)"><g>{heart("#ff6b9d")}<animateTransform '
                   f'attributeName="transform" type="scale" values="0.85;1.1;0.85;1.1;0.85;0.85" '
                   f'keyTimes="0;0.12;0.24;0.36;0.5;1" dur="1.6s" {LOOP}/></g></g>' for x in (-15, 15))
    return (f'{eyes}<path d="M{cx - 9} 161q9 9 18 0" fill="none" stroke="#e6edf3" stroke-width="2" '
            f'stroke-linecap="round"/>')


def crashed(cx):
    """Blue screen of death, on a computer that Theme.flips upside down."""
    return (f'<rect x="{cx - 39}" y="123" width="78" height="52" rx="9" fill="#0078d7"/>'
            f'<text x="{cx - 28}" y="150" fill="#fff" font-size="24">:(</text>'
            f'<path d="M{cx - 28} 159H{cx + 12}M{cx - 28} 166H{cx - 2}" stroke="#fff" stroke-width="2.5" '
            f'stroke-opacity="0.8"/><rect x="{cx + 18}" y="153" width="14" height="14" fill="#fff"/>'
            f'<path d="M{cx + 21} 156h3v3h-3zM{cx + 27} 156h3v3h-3zM{cx + 21} 162h3v3h-3zM{cx + 26} 161h2v2h-2z" '
            f'fill="#0078d7"/>')


def ph_flag(cx):
    """Arm on the left waving the Philippine flag, blue side up."""
    beat = f'dur="2.4s" {LOOP}'

    def wavy(d1, d2, color):
        return f'<path d="{d1}" fill="{color}"><animate attributeName="d" values="{d1};{d2};{d1}" {beat}/></path>'
    return (f'<path d="M{cx - 41} 158Q{cx - 58} 172 {cx - 78} 162" fill="none" stroke="#e6edf3" stroke-width="2.5" '
            f'stroke-linecap="round"/><g transform="translate({cx - 78} 162)"><g><animateTransform '
            f'attributeName="transform" type="rotate" values="-9;5;-9" {beat}/>'
            f'<path d="M0 8V-58" stroke="#d29922" stroke-width="2.5" stroke-linecap="round"/>'
            + wavy("M0 -57Q12 -62 24 -57T46 -57V-43Q35 -38 24 -43T0 -43Z",
                   "M0 -57Q12 -52 24 -57T46 -57V-43Q35 -48 24 -43T0 -43Z", "#0038a8")
            + wavy("M0 -43Q12 -48 24 -43T46 -43V-29Q35 -24 24 -29T0 -29Z",
                   "M0 -43Q12 -38 24 -43T46 -43V-29Q35 -34 24 -29T0 -29Z", "#ce1126")
            + f'<path d="M0 -58L22 -43L0 -28Z" fill="#fff"/><g transform="translate(7.5 -43)">{ph_sun(5)}</g>'
              f'<g transform="translate(3 -52)">{star(2)}</g><g transform="translate(3 -34)">{star(2)}</g>'
              f'<g transform="translate(17 -43)">{star(2)}</g></g>'
              f'<circle r="4" fill="#e6edf3"/></g>')


def crown(cx):
    gems = "".join(f'<circle cx="{x}" cy="-5" r="2.2" fill="{c}"/>' for x, c in ((-14, RED), (0, "#58a6ff"), (14, RED)))
    tips = "".join(f'<circle cx="{x}" cy="{y}" r="2.6" fill="{GOLD}"/>' for x, y in ((-25, -17), (0, -21), (25, -17)))
    return (f'<g transform="translate({cx} 122)"><path d="M-22 0L-25 -16L-12 -8L0 -20L12 -8L25 -16L22 0Z" '
            f'fill="{GOLD}" stroke="#d29922" stroke-linejoin="round"/>{tips}{gems}</g>')


# ── the calendar ────────────────────────────────────────────────────
class Theme(NamedTuple):
    backdrop: Callable
    costume: Callable
    quip: Optional[str] = None  # max 30 chars; None keeps the daily rotation
    hides_face: bool = False  # the costume replaces the bot's own face
    flips: bool = False  # the bot hangs upside down


THEMES = {
    "christmas": Theme(snow.fall, santa_hat, "CVEs came down my chimney."),
    "winter": Theme(snow.fall, santa_hat),
    "new-year": Theme(new_year, trumpet, "new year, same uptime."),
    "lunar-new-year": Theme(lunar, dragon_mask, "may your pods prosper.", True),
    "halloween": Theme(halloween, skull, "the zombie processes are up.", True),
    "valentines": Theme(valentines, heart_eyes, "i'm pushing to prod.", True),
    "april-fools": Theme(blue_screen, crashed, "it's not DNS.", True, True),
    "ph-independence": Theme(independence, ph_flag, "kalayaan! zero dependencies."),
    "sysadmin-day": Theme(sysadmin, crown, "thank a sysadmin today."),
}


def pick(day):
    """Name of the theme for a date, or None on ordinary days. The first match wins."""
    md = (day.month, day.day)
    if md >= (12, 30) or md <= (1, 3):
        return "new-year"
    one_day = {(2, 14): "valentines", (4, 1): "april-fools", (6, 12): "ph-independence"}
    if md in one_day:
        return one_day[md]
    if day.month == 7 and day.weekday() == 4 and day.day > 24:  # last Friday of July
        return "sysadmin-day"
    if any(d - timedelta(days=3) <= day <= d + timedelta(days=7) for d in LUNAR_NEW_YEAR):
        return "lunar-new-year"
    if (10, 15) <= md <= (11, 1):
        return "halloween"
    if day.month == 12:
        return "christmas"
    if day.month == 1:
        return "winter"
    return None


def active(now=None):
    now = now or datetime.now(ZoneInfo(os.environ.get("CARD_TZ", "Asia/Manila")))
    name = os.environ.get("CARD_THEME") or pick(now.date())  # CARD_THEME=none previews a plain day
    return None if name in (None, "none") else THEMES[name]
