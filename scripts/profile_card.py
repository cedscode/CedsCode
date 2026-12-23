#!/usr/bin/env python3
"""Draw the live profile card (card.svg) from public GitHub data.

Runs hourly in .github/workflows/profile-card.yml. Locally:
    python3 scripts/profile_card.py dist        # needs the gh CLI, logged in
Settings come from env: CARD_USER, CARD_TZ.
Optional: TRAFFIC_TOKEN (fine-grained PAT, Administration: read-only on the
profile repo) adds a 30-day view count. GitHub keeps only 14 days of traffic,
so each run merges the daily counts into <out>/views.json, which the workflow
carries over on the profile-card branch.
"""
import json
import os
import random
import subprocess
import sys
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from xml.sax.saxutils import escape
from zoneinfo import ZoneInfo

USER = os.environ.get("CARD_USER", "CedsCode")
GITLAB_USER = os.environ.get("CARD_GITLAB_USER", "Cedscode")
TZ = ZoneInfo(os.environ.get("CARD_TZ", "Asia/Manila"))
STUDYING = "Terraform Associate"
SKILLS = ["bash", "terraform", "aws", "claude"]
# career log: newest 4 shown, keep each under 50 characters
PROJECT_LOG = [  # GitHub card only; the GitLab card lists its own GitLab projects
    "2026-11  claude-scribe --started",
    "2026-11  ecs-fargate-by-hand --shipped",
    "2026-10  terraform-cicd-ops --shipped",
]
CERT_LOG = [  # certs and badges, shown on both cards
    "2026-09  aws-cloudops-associate --passed",
]
VERSION = "v1.0"
# temporary away status: set to None to go back to the hourly shifts
STATUS_OVERRIDE = "back in 5-7 biz days"  # max ~21 chars
QUIP_OVERRIDE = "CVEs came down my chimney."  # max 30 chars
SNOW_MONTHS = (12, 1)  # snow falls on the card in these months; () turns it off

# (start hour, greeting, mood, status, eyes)
SHIFTS = [
    (5, "morning standup energy.", "caffeinated", "deploying", "^ ^"),
    (11, "afternoon deploy window open.", "focused", "shipping", "o o"),
    (17, "evening shift detected.", "curious", "learning", "• •"),
    (22, "late night on-call detected.", "sleepy", "on-call", "u u"),
]
QUIPS = [  # rotates daily, keep each under 30 characters
    "terraform plan: no changes.",
    "it works on my cluster.",
    "the pipeline is green.",
    "rollback plan: ready.",
    "alarms quiet. suspicious.",
    "reading the AWS docs. again.",
    "yaml indentation: correct.",
    "it's always DNS.",
]

MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"
BG, PANEL, BORDER = "#0d1117", "#11161d", "#262c36"
TEXT, DIM, FAINT = "#e6edf3", "#8b949e", "#6e7681"
BLUE, GREEN, PURPLE, PINK, YELLOW = "#58a6ff", "#3fb950", "#a371f7", "#db61a2", "#d29922"
W, H, SPLIT = 820, 410, 505
CW, FS = 8.1, 13.5  # forced char width, font size


def gh(*args, token=None):
    env = {**os.environ, "GH_TOKEN": token} if token else None
    return json.loads(subprocess.run(["gh", "api", *args], check=True, env=env,
                                     capture_output=True, text=True).stdout)



def views_30d(history_file):
    """Merge GitHub's 14-day daily views into a saved history; return the 30-day total or None."""
    history = json.loads(history_file.read_text()) if history_file.exists() else {}
    token = os.environ.get("TRAFFIC_TOKEN")
    if token:
        try:
            for d in gh(f"repos/{USER}/{USER}/traffic/views?per=day", token=token)["views"]:
                day = d["timestamp"][:10]
                history[day] = max(history.get(day, 0), d["count"])
        except (subprocess.CalledProcessError, KeyError, ValueError):
            print("traffic: could not read views, keeping saved history", file=sys.stderr)
    cutoff = (datetime.now(timezone.utc).date() - timedelta(days=60)).isoformat()
    history = {k: v for k, v in sorted(history.items()) if k >= cutoff}
    history_file.write_text(json.dumps(history, indent=1))
    if not history:
        return None
    start = (datetime.now(timezone.utc).date() - timedelta(days=29)).isoformat()
    return sum(v for k, v in history.items() if k >= start)


def fetch():
    q = """query($u:String!){user(login:$u){createdAt
      contributionsCollection{contributionCalendar{totalContributions
        weeks{contributionDays{date contributionCount}}}}}}"""
    u = gh("graphql", "-f", f"query={q}", "-F", f"u={USER}")["data"]["user"]
    cal = u["contributionsCollection"]["contributionCalendar"]
    days = {d["date"]: d["contributionCount"] for w in cal["weeks"] for d in w["contributionDays"]}
    repos = gh(f"users/{USER}/repos?per_page=100&sort=pushed")
    repos = [r for r in repos if not r["fork"] and not r["archived"] and r["name"].lower() != USER.lower()]
    return u["createdAt"], days, cal["totalContributions"], repos


def gitlab(path):
    with urllib.request.urlopen(f"https://gitlab.com/{path}", timeout=30) as r:
        return json.load(r)


def fetch_gitlab(since):
    """Same shape as fetch(), from public GitLab data: projects, contribution calendar."""
    days = gitlab(f"users/{GITLAB_USER}/calendar.json")
    projects = gitlab(f"api/v4/users/{GITLAB_USER}/projects?per_page=100&order_by=last_activity_at")
    repos = []
    for p in projects:
        if p.get("archived") or p.get("forked_from_project") or p["path"].lower() == GITLAB_USER.lower():
            continue
        langs = gitlab(f"api/v4/projects/{p['id']}/languages")
        repos.append({"name": p["path"], "description": p.get("description") or "",
                      "language": max(langs, key=langs.get) if langs else None,
                      "topics": p.get("topics") or [], "created": p["created_at"][:7]})
    return since, days, sum(days.values()), repos


def streak(days, today):
    d = today if days.get(today.isoformat(), 0) else today - timedelta(days=1)
    n = 0
    while days.get(d.isoformat(), 0):
        n += 1
        d -= timedelta(days=1)
    return n


def uptime(created, today):
    c = datetime.fromisoformat(created.replace("Z", "+00:00")).date()
    months = (today.year - c.year) * 12 + today.month - c.month - (today.day < c.day)
    return f"{months // 12}y {months % 12}m"


def wrap(text, width, max_lines):
    lines, cur = [], ""
    for word in text.split():
        if len(cur) + len(word) + (1 if cur else 0) > width:
            lines.append(cur)
            cur = word
        else:
            cur = f"{cur} {word}" if cur else word
    lines.append(cur)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        lines[-1] = lines[-1][: width - 3].rstrip() + "..."
    return lines


def t(x, y, s, color=TEXT, bold=False, anchor=None, fixed=False, extra=""):
    attrs = f' font-weight="700"' if bold else ""
    if anchor:
        attrs += f' text-anchor="{anchor}"'
    if fixed:
        attrs += f' textLength="{len(s) * CW:.1f}" lengthAdjust="spacingAndGlyphs"'
    return f'<text x="{x}" y="{y}" fill="{color}" xml:space="preserve"{attrs}{extra}>{escape(s)}</text>'


def sec(ms):
    return f"{ms / 1000:.2f}s"


def appear(ms, dur=400):
    return f'<animate attributeName="opacity" from="0" to="1" begin="{sec(ms)}" dur="{sec(dur)}" fill="freeze"/>'


def snow():
    """Falling snow in three depths, drawn behind the text. Hidden for reduced-motion users."""
    rng = random.Random(7)  # fixed seed: same flakes on every hourly run
    flakes = []
    # (count, radius, opacity, seconds to fall, sway in px): far, middle, near
    for count, radius, opacity, fall, sway in ((26, 1.0, 0.35, 17, 6), (16, 1.6, 0.5, 12, 11), (9, 2.4, 0.65, 9, 16)):
        for _ in range(count):
            x, dur = rng.uniform(0, W), fall * rng.uniform(0.85, 1.2)
            side = rng.choice((-1, 1)) * sway
            path = ";".join(f"{x + dx * side:.1f} {-8 + (H + 16) * i / 4:.1f}" for i, dx in enumerate((0, 1, 0, -1, 0)))
            # negative begin: the card is already snowing when it loads
            flakes.append(f'<circle r="{radius}" fill="#fff" fill-opacity="{opacity}">'
                          f'<animateTransform attributeName="transform" type="translate" values="{path}" '
                          f'dur="{dur:.2f}s" begin="-{rng.uniform(0, dur):.2f}s" repeatCount="indefinite"/></circle>')
    return ('<style>@media (prefers-reduced-motion: reduce){.snow{display:none}}</style>'
            f'<clipPath id="snow"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="13.5"/></clipPath>'
            f'<g class="snow" clip-path="url(#snow)">{"".join(flakes)}</g>')


def bot(cx, mood, eyes):
    """Server-bot whose face and motion follow the mood."""
    cy = 150  # eye line
    loop = 'repeatCount="indefinite"'

    def eye_text(e, extra=""):
        return t(cx, cy, e, TEXT, True, anchor="middle", extra=' font-size="16"' + extra)

    def blink(e):
        return (f'<g>{eye_text(e)}<animate attributeName="opacity" values="1;0" keyTimes="0;0.95" '
                f'calcMode="discrete" dur="4s" {loop}/></g>'
                f'<g opacity="0">{eye_text("- -")}<animate attributeName="opacity" values="0;1" '
                f'keyTimes="0;0.95" calcMode="discrete" dur="4s" {loop}/></g>')

    smile = f'<path d="M{cx - 9} 160 q9 8 18 0" fill="none" stroke="{TEXT}" stroke-width="2" stroke-linecap="round"/>'
    light_dur = "1.4s"
    face, extra, motion = blink(eyes) + smile, "", ""

    if mood == "caffeinated":  # big grin, jittery bursts, fast antenna light
        face = blink("^ ^") + (f'<path d="M{cx - 11} 159 q11 11 22 0 z" fill="{TEXT}" stroke="{TEXT}" '
                               f'stroke-width="2" stroke-linejoin="round"/>')
        light_dur = "0.5s"
        motion = (f'<animateTransform attributeName="transform" type="translate" dur="2.5s" {loop} '
                  f'values="0 0;1.5 -1;-1.5 1;1.5 1;-1 -1;0 0;0 0" keyTimes="0;0.04;0.08;0.12;0.16;0.2;1"/>')
    elif mood == "focused":  # eyes scan left and right, flat mouth
        face = (f'<g>{blink("o o")}<animateTransform attributeName="transform" type="translate" dur="5s" {loop} '
                f'values="0 0;-6 0;-6 0;6 0;6 0;0 0" keyTimes="0;0.15;0.4;0.55;0.8;1"/></g>'
                f'<line x1="{cx - 7}" y1="163" x2="{cx + 7}" y2="163" stroke="{TEXT}" stroke-width="2" '
                f'stroke-linecap="round"/>')
    elif mood == "curious":  # head tilts, a "?" pops up
        face = blink("• •") + f'<circle cx="{cx}" cy="163" r="3.5" fill="none" stroke="{TEXT}" stroke-width="2"/>'
        motion = (f'<animateTransform attributeName="transform" type="rotate" dur="4s" {loop} '
                  f'values="0 {cx} 176;-8 {cx} 176;-8 {cx} 176;0 {cx} 176;0 {cx} 176" keyTimes="0;0.15;0.5;0.65;1"/>')
        extra = (f'<text x="{cx + 50}" y="122" fill="{YELLOW}" font-size="18" font-weight="700" opacity="0">?'
                 f'<animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;0.15;0.5;0.65;1" dur="4s" {loop}/>'
                 f'</text>')
    elif mood == "sleepy":  # eyes shut, slow breathing, floating z's
        face = (eye_text("- -") + f'<line x1="{cx - 5}" y1="163" x2="{cx + 5}" y2="163" stroke="{TEXT}" '
                f'stroke-width="2" stroke-linecap="round"/>')
        light_dur = "3s"
        motion = (f'<animateTransform attributeName="transform" type="translate" dur="3s" {loop} '
                  f'values="0 0;0 1.5;0 0"/>')
        for i, size in enumerate((11, 14, 17)):
            begin = f"{i * 0.8:.1f}s"
            extra += (f'<text x="{cx + 44 + i * 8}" y="128" fill="{BLUE}" font-size="{size}" font-weight="700" '
                      f'opacity="0">z<animate attributeName="opacity" values="0;1;0" dur="2.4s" begin="{begin}" {loop}/>'
                      f'<animateTransform attributeName="transform" type="translate" values="0 0;4 -16" dur="2.4s" '
                      f'begin="{begin}" {loop}/></text>')

    head = (f'<line x1="{cx}" y1="112" x2="{cx}" y2="122" stroke="{DIM}" stroke-width="2"/>'
            f'<circle cx="{cx}" cy="109" r="4" fill="{GREEN}">'
            f'<animate attributeName="opacity" values="1;0.3;1" dur="{light_dur}" {loop}/></circle>'
            f'<rect x="{cx - 40}" y="122" width="80" height="54" rx="10" fill="{BG}" stroke="{TEXT}" stroke-width="2"/>'
            + face)
    stand = (f'<line x1="{cx - 14}" y1="176" x2="{cx - 18}" y2="188" stroke="{DIM}" stroke-width="2"/>'
             f'<line x1="{cx + 14}" y1="176" x2="{cx + 18}" y2="188" stroke="{DIM}" stroke-width="2"/>'
             f'<line x1="{cx - 28}" y1="188" x2="{cx + 28}" y2="188" stroke="{DIM}" stroke-width="2"/>')
    return f'{stand}<g>{head}{motion}</g>{extra}'


def build(created, days, total, repos, views, now, host="github"):
    today = now.date()
    shift = [s for s in SHIFTS if now.hour >= s[0]]
    _, greeting, mood, status, eyes = shift[-1] if shift else SHIFTS[-1]
    forced = [s for s in SHIFTS if s[2] == os.environ.get("CARD_MOOD")]
    if forced:  # preview a mood locally: CARD_MOOD=curious
        _, greeting, mood, status, eyes = forced[0]
    n = streak(days, today)
    streak_line = f"streak: {n} days shipping" if n >= 2 else f"contributions this year: {total}"
    quip = QUIPS[today.toordinal() % len(QUIPS)]
    status = STATUS_OVERRIDE or status
    quip = QUIP_OVERRIDE or quip

    working = repos[0] if repos else None

    b, defs = [], []
    L, LI = 30, 46  # left text x, indented x
    hr = lambda y, x1, x2: f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" stroke="{BORDER}"/>'

    # frame + title bar
    b.append(f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="14" fill="{PANEL}" stroke="{BORDER}"/>')
    if today.month in SNOW_MONTHS:
        b.append(snow())
    b.append(hr(52, 0.5, W - 0.5))
    b += [f'<circle cx="{28 + i * 22}" cy="26" r="6.5" fill="{c}"/>'
          for i, c in enumerate(("#ff5f56", "#ffbd2e", "#27c93f"))]
    b.append(t(W / 2, 31, "profile.sh", DIM, anchor="middle"))
    b.append(f'<circle cx="{W - 92}" cy="26" r="4.5" fill="{GREEN}">'
             f'<animate attributeName="opacity" values="1;0.35;1" dur="2s" repeatCount="indefinite"/></circle>')
    b.append(t(W - 80, 31, "online", DIM))
    b.append(f'<line x1="{SPLIT}" y1="52" x2="{SPLIT}" y2="{H - 0.5}" stroke="{BORDER}"/>')

    # left 1: greeting
    b.append(f'<g opacity="0">{appear(150)}{t(L, 82, greeting, DIM)}{t(L, 102, streak_line, BLUE)}</g>')
    b.append(hr(118, L - 4, SPLIT - 26))

    # left 2: working knowledge
    spans = "".join((f'<tspan fill="{FAINT}"> · </tspan>' if i else "")
                    + f'<tspan fill="{(BLUE, GREEN, PURPLE, PINK)[i % 4]}">{escape(x)}</tspan>'
                    for i, x in enumerate(SKILLS))
    b.append(f'<g opacity="0">{appear(450)}{t(L, 142, "$ working knowledge of:", DIM)}'
             f'<text x="{LI}" y="162" font-weight="700" xml:space="preserve">{spans}</text></g>')
    b.append(hr(178, L - 4, SPLIT - 26))

    # left 3: currently working on
    if working:
        b.append(f'<g opacity="0">{appear(900)}{t(L, 202, "$ currently working on:", DIM)}'
                 f'{t(LI, 222, "→ " + working["name"], TEXT, True)}</g>')
    b.append(hr(238, L - 4, SPLIT - 26))

    # left 4: career log, entries typed
    b.append(f'<g opacity="0">{appear(1200)}{t(L, 262, "$ git log --career", DIM)}</g>')
    projects = ([f"{r['created']}  {r['name']} --started" for r in repos if r.get("created")]
                if host == "gitlab" else PROJECT_LOG)
    career = sorted(projects + CERT_LOG, key=lambda e: e[:7], reverse=True)
    if career:
        start, y = 1700, 284
        lines = [f"→ {e}"[:50] for e in career[:4]]
        for i, line in enumerate(lines):
            dur = len(line) * 30
            vals = ";".join(f"{k * CW:.1f}" for k in range(len(line) + 1))
            defs.append(f'<clipPath id="d{i}"><rect x="{LI}" y="{y - 13}" height="18" width="0">'
                        f'<animate attributeName="width" values="{vals}" calcMode="discrete" begin="{sec(start)}" '
                        f'dur="{sec(dur)}" fill="freeze"/></rect></clipPath>')
            b.append(t(LI, y, line, DIM, fixed=True, extra=f' clip-path="url(#d{i})"'))
            xs = ";".join(f"{LI + k * CW:.1f}" for k in range(len(line) + 1))
            last = i == len(lines) - 1
            tail = (f'<animate attributeName="opacity" values="1;0" calcMode="discrete" dur="1s" '
                    f'begin="{sec(start + dur)}" repeatCount="indefinite"/>' if last else
                    f'<set attributeName="visibility" to="hidden" begin="{sec(start + dur)}" fill="freeze"/>')
            b.append(f'<rect x="{LI}" y="{y - 11}" width="{CW}" height="15" fill="{FAINT}" visibility="hidden">'
                     f'<set attributeName="visibility" to="visible" begin="{sec(start)}" fill="freeze"/>'
                     f'<animate attributeName="x" values="{xs}" calcMode="discrete" begin="{sec(start)}" '
                     f'dur="{sec(dur)}" fill="freeze"/>{tail}</rect>')
            start += dur + 120
            y += 18

    # right pane
    RX, RC = SPLIT + 30, (SPLIT + W) / 2
    b.append(t(RX, 82, f"{USER.lower()}.exe", DIM))
    b.append(hr(96, RX - 4, W - 30))
    b.append(bot(RC, mood, eyes))
    b.append(t(RC, 210, f"mood: {mood}", DIM, anchor="middle"))
    b.append(f'<g opacity="0">{appear(800)}{t(RC, 230, quip, TEXT, True, anchor="middle")}</g>')
    b.append(hr(248, RX - 4, W - 30))
    b.append(t(RX, 272, "status:   ", BLUE) + t(RX + 10 * CW, 272, status, BLUE))
    b.append(t(RX, 292, "studying: ", DIM) + t(RX + 10 * CW, 292, STUDYING, DIM))
    b.append(hr(308, RX - 4, W - 30))
    b.append(t(RX, 332, "uptime:   ", DIM) + t(RX + 10 * CW, 332, f"{uptime(created, today)} on {host}", DIM))
    if views is not None:
        b.append(t(RX, 352, "visitors: ", DIM) + t(RX + 10 * CW, 352, f"{views} · last 30d", GREEN))

    # footer
    b.append(hr(H - 44, 0.5, W - 0.5))
    x = L
    for i, (w, c) in enumerate(((100, GREEN), (70, BLUE), (118, PURPLE), (82, PINK))):
        b.append(f'<rect x="{x}" y="{H - 25}" width="0" height="5" rx="2.5" fill="{c}">'
                 f'<animate attributeName="width" from="0" to="{w}" begin="{sec(200 + i * 200)}" dur="0.6s" '
                 f'fill="freeze"/></rect>')
        x += w + 10
    b.append(t(W - 30, H - 17, VERSION, DIM, anchor="end"))

    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
            f'font-family="{MONO}" font-size="{FS}">\n<defs>{"".join(defs)}</defs>\n'
            + "\n".join(b) + "\n</svg>\n")


if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "dist")
    out.mkdir(parents=True, exist_ok=True)
    views = views_30d(out / "views.json")
    created, days, total, repos = fetch()
    now = datetime.now(TZ)
    (out / "card.svg").write_text(build(created, days, total, repos, views, now), encoding="utf-8")
    print(f"wrote {out / 'card.svg'}")
    # GitLab profile copy: GitLab projects, calendar and join date; no visitor count (GitHub traffic only)
    since = os.environ.get("CARD_GITLAB_SINCE")
    if since:
        (out / "card-gitlab.svg").write_text(
            build(*fetch_gitlab(since), None, now, host="gitlab"), encoding="utf-8")
        print(f"wrote {out / 'card-gitlab.svg'}")
