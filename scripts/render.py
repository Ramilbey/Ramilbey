#!/usr/bin/env python3
"""Renders the SVG cards for the Ramilbey profile README.

    python3 scripts/render.py static  assets        # header + project cards (committed)
    python3 scripts/render.py dynamic dist          # stats, languages, trophies (GitHub Action)
    python3 scripts/render.py dynamic dist --data data.json   # render from cached data

Dynamic cards read the GitHub GraphQL API with $GH_TOKEN. Standard library only.
"""
import datetime as dt
import json
import math
import os
import sys
import urllib.request
from xml.sax.saxutils import escape

LOGIN = "Ramilbey"

THEMES = {
    "dark": dict(bg="#0a0a0a", border="#262626", fg="#fafafa", fg2="#d4d4d4", muted="#a3a3a3",
                 faint="#525252", line="#1f1f1f", ink="#ffffff", bar=["#fafafa", "#d4d4d4", "#a3a3a3", "#737373", "#525252", "#404040"]),
    "light": dict(bg="#ffffff", border="#e5e5e5", fg="#0a0a0a", fg2="#262626", muted="#525252",
                  faint="#a3a3a3", line="#f0f0f0", ink="#000000", bar=["#0a0a0a", "#262626", "#525252", "#737373", "#a3a3a3", "#d4d4d4"]),
}
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"


def svg(w, h, body, t, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{escape(title)}"><title>{escape(title)}</title>'
            f'<style>text{{font-family:{SANS}}} .m{{font-family:{MONO}}}</style>'
            f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="14" fill="{t["bg"]}" stroke="{t["border"]}"/>'
            f'{body}</svg>\n')


def text(x, y, s, size, fill, weight=400, cls="", anchor="start", extra=""):
    c = f' class="{cls}"' if cls else ""
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" '
            f'text-anchor="{anchor}"{c} {extra}>{escape(str(s))}</text>')


def fmt(n):
    return f"{n:,}"


def wrap(s, width):
    lines, cur = [], ""
    for word in s.split():
        if cur and len(cur) + 1 + len(word) > width:
            lines.append(cur)
            cur = word
        else:
            cur = f"{cur} {word}".strip()
    return lines + ([cur] if cur else [])


# ---------------------------------------------------------------- static cards

PHRASES = [
    "building BirZum: a marketplace for products, services & bookings",
    "Flutter / Spring Boot / PostgreSQL / React",
    "shipping end to end: app, API, admin panel, infra",
]


HEADER_STYLE = dict(layout="terminal", deco="stars")  # the variant the README uses


def typing(t, x0, y0, fs, cw, center=None):
    """Typewriter line. Reveals text with a translated clip rect (transform works in every browser)."""
    seg = 5.0
    total = seg * len(PHRASES)
    css = ["@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:0}}", ".caret{animation:blink 1s step-end infinite}"]
    out = []
    for i, p in enumerate(PHRASES):
        n, full = len(p), len(p) * cw
        tx = center - full / 2 if center else x0
        a = i * seg / total * 100
        te = (i * seg + 0.045 * n) / total * 100
        he = (i * seg + seg - 0.9) / total * 100
        g = (i * seg + seg - 0.35) / total * 100
        st = f"animation-timing-function:steps({n},end)"
        css.append(f"@keyframes m{i}{{0%{{transform:translateX(0)}}{a:.3f}%{{transform:translateX(0);{st}}}"
                   f"{te:.3f}%{{transform:translateX({full}px)}}{he:.3f}%{{transform:translateX({full}px);{st}}}"
                   f"{g:.3f}%{{transform:translateX(0)}}100%{{transform:translateX(0)}}}}")
        first = "" if a == 0 else "0%{opacity:0}"
        css.append(f"@keyframes o{i}{{{first}{a:.3f}%{{opacity:1}}{g:.3f}%{{opacity:0}}100%{{opacity:0}}}}")
        css.append(f".r{i}{{animation:m{i} {total}s infinite}}"
                   f".k{i}{{opacity:0;animation:m{i} {total}s infinite,o{i} {total}s step-end infinite}}")
        out.append(f'<clipPath id="p{i}"><rect class="r{i}" x="{tx - full - 2}" y="{y0 - 17}" width="{full + 2}" height="24"/></clipPath>'
                   f'<text class="m" x="{tx}" y="{y0}" font-size="{fs}" fill="{t["fg2"]}" textLength="{full}" '
                   f'lengthAdjust="spacingAndGlyphs" clip-path="url(#p{i})">{escape(p)}</text>'
                   f'<g class="k{i}"><rect class="caret" x="{tx + 1}" y="{y0 - 13}" width="8" height="16" fill="{t["fg"]}"/></g>')
    return css, "".join(out)


def _rng(seed):
    x = seed
    def r():
        nonlocal x
        x = (x * 1103515245 + 12345) % 2 ** 31
        return x / 2 ** 31
    return r


def deco(kind, t, w, h, cx, cy):
    ink = t["ink"]
    css, out = [], []
    if kind == "orbit":
        out.append(f'<rect width="{w}" height="{h}" fill="url(#grid)" mask="url(#fm)"/>')
        out += [f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{ink}" stroke-opacity="{op}"{d}/>'
                for r, op, d in [(150, .07, ""), (112, .09, ' stroke-dasharray="2 6"'), (74, .11, ""), (36, .14, ' stroke-dasharray="1 4"')]]
        css.append(f"@keyframes spin{{to{{transform:rotate(360deg)}}}}.orb{{transform-origin:{cx}px {cy}px;animation:spin 60s linear infinite}}")
        out.append(f'<g class="orb"><circle cx="{cx}" cy="{cy - 112}" r="3" fill="{ink}" fill-opacity=".55"/>'
                   f'<circle cx="{cx + 112}" cy="{cy}" r="2" fill="{ink}" fill-opacity=".35"/>'
                   f'<circle cx="{cx}" cy="{cy + 74}" r="2.5" fill="{ink}" fill-opacity=".45"/></g>')
    elif kind == "girih":
        s, c, R = 64, 32, 17
        ri = R * math.cos(math.pi / 4) / math.cos(math.pi / 8)
        pts = " ".join(f"{c + (R if k % 2 == 0 else ri) * math.cos(k * math.pi / 8 - math.pi / 2):.2f},"
                       f"{c + (R if k % 2 == 0 else ri) * math.sin(k * math.pi / 8 - math.pi / 2):.2f}" for k in range(16))
        lines = "".join(f'<line x1="{c + R * math.cos(k * math.pi / 4):.2f}" y1="{c + R * math.sin(k * math.pi / 4):.2f}" '
                        f'x2="{c + (c if k % 2 == 0 else c * 1.4142) * math.cos(k * math.pi / 4):.2f}" '
                        f'y2="{c + (c if k % 2 == 0 else c * 1.4142) * math.sin(k * math.pi / 4):.2f}"/>' for k in range(8))
        out.append(f'<defs><pattern id="gi" width="{s}" height="{s}" patternUnits="userSpaceOnUse" x="{cx - c}" y="{cy - c}">'
                   f'<g fill="none" stroke="{ink}" stroke-opacity=".16"><polygon points="{pts}"/>'
                   f'<circle cx="{c}" cy="{c}" r="5"/>{lines}</g></pattern></defs>'
                   f'<rect width="{w}" height="{h}" fill="url(#gi)" mask="url(#fm)"/>')
        css.append(f"@keyframes glow{{0%,100%{{opacity:.0}}50%{{opacity:1}}}}.gl{{animation:glow 6s ease-in-out infinite}}")
        out.append(f'<g class="gl"><polygon points="{pts}" transform="translate({cx - c} {cy - c})" fill="none" stroke="{ink}" stroke-opacity=".5"/></g>')
    elif kind == "dots":
        step, rad = 15, 230
        css.append("@keyframes rp{0%,100%{opacity:.3}50%{opacity:1}}")
        for band in range(9):
            css.append(f".b{band}{{animation:rp 3.2s ease-in-out {-band * .3:.1f}s infinite}}")
        groups = {}
        for gx in range(int(cx - rad), int(cx + rad), step):
            for gy in range(10, h, step):
                d = math.hypot(gx - cx, gy - cy)
                if d >= rad or gx < 0 or gx > w:
                    continue
                r = 2.6 * (1 - d / rad) ** .9 + .35
                groups.setdefault(min(8, int(d / 28)), []).append(f'<circle cx="{gx}" cy="{gy}" r="{r:.2f}"/>')
        out.append('<g mask="url(#fm2)">' + "".join(
            f'<g class="b{b}" fill="{ink}" fill-opacity=".7">{"".join(cs)}</g>' for b, cs in groups.items()) + "</g>")
    elif kind == "squares":
        rnd = _rng(7)
        css.append("@keyframes tw{0%,100%{opacity:.12}50%{opacity:.9}}")
        ops = [.05, .13, .26, .5, .85]
        for col in range(int((cx - 250) / 15), int(w / 15) + 1):
            for row in range(0, int(h / 15) + 1):
                x, y = col * 15 + 6, row * 15 + 5
                d = math.hypot(x - cx, (y - cy) * 1.3)
                p = max(0, 1 - d / 300)
                v = rnd()
                lvl = 0 if v > p * 1.2 else min(4, int(rnd() * 5 * p + .5))
                anim = ""
                if lvl >= 2 and rnd() < .18:
                    anim = f' style="animation:tw {3 + rnd() * 4:.1f}s ease-in-out {-rnd() * 6:.1f}s infinite"'
                out.append(f'<rect x="{x}" y="{y}" width="11" height="11" rx="2.5" fill="{ink}" fill-opacity="{ops[lvl]}"{anim}/>')
        out = [f'<g mask="url(#fm2)">{"".join(out)}</g>']
    elif kind == "topo":
        css.append(f"@keyframes spin{{to{{transform:rotate(360deg)}}}}.tp{{transform-origin:{cx}px {cy}px;animation:spin 140s linear infinite}}")
        paths = []
        for k in range(1, 12):
            base = 15 * k
            pts = []
            for deg in range(0, 360, 4):
                a = math.radians(deg)
                r = base * (1 + .13 * math.sin(3 * a + k * .7) + .07 * math.sin(5 * a - k * .4) + .04 * math.sin(2 * a + k))
                pts.append(f"{cx + r * math.cos(a):.1f},{cy + r * math.sin(a):.1f}")
            paths.append(f'<polygon points="{" ".join(pts)}" fill="none" stroke="{ink}" stroke-opacity="{.2 - k * .012:.3f}"/>')
        out.append(f'<g class="tp">{"".join(paths)}</g><circle cx="{cx}" cy="{cy}" r="2.5" fill="{ink}" fill-opacity=".6"/>')
    elif kind == "stars":
        rnd = _rng(11)
        css.append("@keyframes tw{0%,100%{opacity:.15}50%{opacity:1}}")
        pts = []
        for _ in range(85):
            x, y = 380 + rnd() * (w - 390), 8 + rnd() * (h - 16)
            r, op = .5 + rnd() ** 3 * 1.3, .25 + rnd() * .6
            anim = f' style="animation:tw {2 + rnd() * 4:.1f}s ease-in-out {-rnd() * 5:.1f}s infinite"' if rnd() < .3 else ""
            pts.append((x, y))
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.2f}" fill="{ink}" fill-opacity="{op:.2f}"{anim}/>')
        con = [(520, 70), (566, 52), (610, 80), (652, 70), (668, 118), (640, 156), (690, 196)]
        out.append(f'<polyline points="{" ".join(f"{x},{y}" for x, y in con)}" fill="none" stroke="{ink}" stroke-opacity=".22"/>')
        out += [f'<circle cx="{x}" cy="{y}" r="1.8" fill="{ink}" fill-opacity=".8"/>' for x, y in con]
        mx, my = cx + 40, cy - 30
        out.append(f'<defs><mask id="moon"><rect width="{w}" height="{h}" fill="#fff"/><circle cx="{mx + 12}" cy="{my - 8}" r="25" fill="#000"/></mask></defs>'
                   f'<circle cx="{mx}" cy="{my}" r="58" fill="{ink}" fill-opacity=".03"/>'
                   f'<circle cx="{mx}" cy="{my}" r="28" fill="{ink}" fill-opacity=".85" mask="url(#moon)"/>')
    return css, "".join(out)


def header(t, mode, layout=None, deco_kind=None):
    layout = layout or HEADER_STYLE["layout"]
    deco_kind = deco_kind or HEADER_STYLE["deco"]
    w, h = 840, 250
    fs, cw = 15, 9.0
    cx, cy = (w / 2, h / 2) if layout == "centered" else ((780, 125) if layout == "editor" else (700, 125))
    dcss, dsvg = deco(deco_kind, t, w, h, cx, cy) if deco_kind != "none" else ([], "")
    fade_r = "55%" if layout == "centered" else "70%"
    defs = (f'<defs><pattern id="grid" width="28" height="28" patternUnits="userSpaceOnUse">'
            f'<path d="M28 0H0V28" fill="none" stroke="{t["ink"]}" stroke-opacity=".05"/></pattern>'
            f'<radialGradient id="fade" cx="{cx / w * 100:.0f}%" cy="50%" r="{fade_r}"><stop offset="0" stop-color="#fff"/>'
            f'<stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
            f'<mask id="fm"><rect width="{w}" height="{h}" fill="url(#fade)"/></mask>'
            f'<radialGradient id="fade2" gradientUnits="userSpaceOnUse" cx="{cx}" cy="{cy}" r="250">'
            f'<stop offset=".2" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
            f'<mask id="fm2"><rect width="{w}" height="{h}" fill="url(#fade2)"/></mask>'
            f'<clipPath id="card"><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="13"/></clipPath></defs>')
    back = f'<g clip-path="url(#card)">{dsvg}</g>'
    if layout == "editor":
        tcss = ["@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:0}}", ".caret{animation:blink 1s step-end infinite}"]
        K, S, C, P = t["fg"], t["fg2"], t["faint"], t["muted"]
        code = [
            [("class ", K), ("Ramilbey ", S), ("extends ", K), ("Developer {", P)],
            [("  final ", K), ("role = ", P), ("'full-stack'", S), (";", P), ("      // mobile, backend, web", C)],
            [("  final ", K), ("building = ", P), ("'BirZum'", S), (";", P), ("      // bir-zum.uz", C)],
            [("  final ", K), ("stack = [", P), ("'Flutter', 'Spring Boot', 'PostgreSQL', 'React'", S), ("];", P)],
            [("  final ", K), ("motto = ", P), ("'doer'", S), (";", P)],
            [("}", P)],
        ]
        body = [f'<circle cx="{24 + i * 16}" cy="23" r="5" fill="{t["ink"]}" fill-opacity="{op}"/>' for i, op in enumerate((.35, .22, .12))],
        body = list(body[0])
        body.append(f'<rect x="84" y="10" width="128" height="34" fill="{t["ink"]}" fill-opacity=".04"/>')
        body.append(text(148, 32, "ramilbey.dart", 12, t["fg2"], cls="m", anchor="middle"))
        body.append(f'<line x1="1" y1="44" x2="{w - 1}" y2="44" stroke="{t["border"]}"/>')
        for i, ln in enumerate(code):
            y = 84 + i * 26
            body.append(text(30, y, str(i + 1), 13, t["faint"], cls="m", anchor="end"))
            n = sum(len(s) for s, _ in ln)
            spans = "".join(f'<tspan fill="{col}">{escape(s)}</tspan>' for s, col in ln)
            body.append(f'<text class="m" x="50" y="{y}" font-size="{fs}" textLength="{n * cw}" lengthAdjust="spacingAndGlyphs" xml:space="preserve">{spans}</text>')
        body.append(f'<rect class="caret" x="{50 + 22 * cw + 2}" y="{84 + 4 * 26 - 13}" width="8" height="16" fill="{t["fg"]}"/>')
        return svg(w, h, f'<style>{"".join(tcss + dcss)}</style>{defs}{back}{"".join(body)}', t, "Ramilbey, full-stack developer")
    if layout == "centered":
        tcss, tsvg = typing(t, 0, 206, fs, cw, center=w / 2)
        pill_w = 48
        body = (text(w / 2 - 8, 58, "~/ramilbey", 13, t["muted"], cls="m", anchor="end")
                + f'<rect x="{w / 2 + 4}" y="43" width="{pill_w}" height="21" rx="10.5" fill="{t["bg"]}" stroke="{t["border"]}"/>'
                + text(w / 2 + 4 + pill_w / 2, 58, "doer", 12, t["fg2"], cls="m", anchor="middle")
                + text(w / 2, 124, "Ramilbey", 62, t["fg"], 700, anchor="middle", extra='letter-spacing="-2"')
                + text(w / 2, 158, "Full-stack developer. Mobile, backend, web, and the servers they run on.", 16, t["muted"], anchor="middle")
                + tsvg)
        return svg(w, h, f'<style>{"".join(tcss + dcss)}</style>{defs}{back}{body}', t, "Ramilbey, full-stack developer")
    x0, y0 = 44, 205
    tcss, tsvg = typing(t, x0 + 20, y0, fs, cw)
    body = (text(x0, 58, "~/ramilbey", 13, t["muted"], cls="m")
            + f'<rect x="{x0 + 104}" y="43" width="48" height="21" rx="10.5" fill="none" stroke="{t["border"]}"/>'
            + text(x0 + 128, 58, "doer", 12, t["fg2"], cls="m", anchor="middle")
            + text(x0 - 3, 122, "Ramilbey", 58, t["fg"], 700, extra='letter-spacing="-2"')
            + text(x0, 156, "Full-stack developer. Mobile, backend, web, and the servers they run on.", 16, t["muted"])
            + f'<line x1="{x0}" y1="178" x2="{x0 + 380}" y2="178" stroke="{t["border"]}"/>'
            + text(x0, y0, "›", fs + 2, t["fg"], 700, cls="m")
            + tsvg)
    return svg(w, h, f'<style>{"".join(tcss + dcss)}</style>{defs}{back}{body}', t, "Ramilbey, full-stack developer")


PROJECTS = [
    dict(slug="birzum", no="01", kind="Product", name="BirZum",
         desc="Marketplace for products, services and bookings in Uzbekistan. Android app, REST API and admin panel, built and run end to end.",
         tags=["Flutter", "Spring Boot", "PostgreSQL", "React"], link="bir-zum.uz", live=True),
    dict(slug="yapoz", no="02", kind="Hackathon", name="Yapoz",
         desc="Turns customer chats into reviewable orders for small businesses. Built for SDC Hackathon 2026.",
         tags=["Next.js", "TypeScript", "Postgres", "AI"], link="yapoz.vercel.app", live=True),
    dict(slug="smart-school", no="03", kind="EdTech", name="Smart Schools",
         desc="Learning platform for Uzbek schools: Telegram bot and Mini App, AI tutor, teacher portal with live classroom games.",
         tags=["TypeScript", "React", "Telegram", "AI"], link="Ramilbey/smart-school", live=False),
    dict(slug="sovereign-messenger", no="04", kind="Infra", name="Sovereign Messenger",
         desc="Self-hosted secure messaging on Matrix Synapse with a custom Element Web client, behind Nginx and TLS.",
         tags=["Matrix", "TypeScript", "Docker", "Nginx"], link="Ramilbey/Sovereign-Messenger", live=False),
]


def project_card(p, t):
    w, h = 410, 196
    body = [text(24, 36, f'{p["no"]}  /  {p["kind"].upper()}', 11, t["faint"], cls="m", extra='letter-spacing="1"'),
            text(w - 24, 38, "↗", 16, t["muted"], anchor="end"),
            text(24, 70, p["name"], 22, t["fg"], 650, extra='letter-spacing="-.4"')]
    for i, ln in enumerate(wrap(p["desc"], 54)[:3]):
        body.append(text(24, 96 + i * 19, ln, 13, t["muted"]))
    x = 24
    for tag in p["tags"]:
        tw = len(tag) * 6.6 + 18
        body.append(f'<rect x="{x}" y="152" width="{tw:.1f}" height="22" rx="11" fill="none" stroke="{t["border"]}"/>')
        body.append(text(x + tw / 2, 167, tag, 11, t["fg2"], cls="m", anchor="middle"))
        x += tw + 6
    return svg(w, h, "".join(body), t, f'{p["name"]}: {p["desc"]}')


def render_static(out):
    os.makedirs(out, exist_ok=True)
    for mode, t in THEMES.items():
        write(out, f"header-{mode}.svg", header(t, mode))
        for p in PROJECTS:
            write(out, f'{p["slug"]}-{mode}.svg', project_card(p, t))


# ---------------------------------------------------------------- data

Q_USER = """query($login:String!){user(login:$login){createdAt followers{totalCount}
 pullRequests{totalCount} issues{totalCount}
 repositories(ownerAffiliations:OWNER,isFork:false,first:100){totalCount nodes{name isPrivate stargazerCount
  languages(first:12,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}}}}"""
Q_YEAR = """query($login:String!,$from:DateTime!,$to:DateTime!){user(login:$login){
 contributionsCollection(from:$from,to:$to){totalCommitContributions restrictedContributionsCount
  contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}"""


def gql(token, query, **vars_):
    req = urllib.request.Request("https://api.github.com/graphql",
                                 data=json.dumps({"query": query, "variables": vars_}).encode(),
                                 headers={"Authorization": f"bearer {token}", "User-Agent": "profile-cards"})
    with urllib.request.urlopen(req, timeout=60) as r:
        res = json.load(r)
    if res.get("errors"):
        raise SystemExit(f"GraphQL error: {res['errors']}")
    return res["data"]["user"]


def collect(token):
    u = gql(token, Q_USER, login=LOGIN)
    created = dt.datetime.fromisoformat(u["createdAt"].replace("Z", "+00:00"))
    now = dt.datetime.now(dt.timezone.utc)
    days, commits = {}, 0
    start = created
    while start < now:
        end = min(start + dt.timedelta(days=365), now)
        c = gql(token, Q_YEAR, login=LOGIN, **{"from": start.isoformat(), "to": end.isoformat()})["contributionsCollection"]
        commits += c["totalCommitContributions"]
        for wk in c["contributionCalendar"]["weeks"]:
            for d in wk["contributionDays"]:
                days[d["date"]] = d["contributionCount"]
        start = end
    langs = {}
    repos = u["repositories"]["nodes"]
    for r in repos:
        for e in r["languages"]["edges"]:
            langs.setdefault(e["node"]["name"], []).append(e["size"])
    return dict(created=created.date().isoformat(), today=now.date().isoformat(), days=days, commits=commits,
                prs=u["pullRequests"]["totalCount"], issues=u["issues"]["totalCount"],
                followers=u["followers"]["totalCount"],
                repos=sum(1 for r in repos if not r["isPrivate"]),
                stars=sum(r["stargazerCount"] for r in repos if not r["isPrivate"]), langs=langs)


# ---------------------------------------------------------------- dynamic cards

NOISE = {"Dockerfile", "Shell", "Batchfile", "Perl", "Makefile", "PowerShell", "Procfile"}


def streaks(days, today):
    ds = sorted(d for d in days if d <= today)
    longest, cur_run, run_start, best = 0, 0, None, (None, None)
    prev = None
    for d in ds:
        if days[d] > 0:
            if cur_run and prev and (dt.date.fromisoformat(d) - dt.date.fromisoformat(prev)).days == 1 and days[prev] > 0:
                cur_run += 1
            else:
                cur_run, run_start = 1, d
            if cur_run > longest:
                longest, best = cur_run, (run_start, d)
        else:
            cur_run = 0
        prev = d
    # current streak: walk back from today (today with zero contributions does not break it yet)
    day = dt.date.fromisoformat(today)
    if days.get(day.isoformat(), 0) == 0:
        day -= dt.timedelta(days=1)
    cur, end = 0, day
    while days.get(day.isoformat(), 0) > 0:
        cur += 1
        day -= dt.timedelta(days=1)
    return dict(longest=longest, longest_range=best, current=cur,
                current_range=((day + dt.timedelta(days=1)).isoformat(), end.isoformat()) if cur else (None, None))


def short(d, year=True):
    x = dt.date.fromisoformat(d)
    return x.strftime("%b %-d, %Y") if year else x.strftime("%b %-d")


def stats_card(data, t):
    w, h = 840, 268
    s = streaks(data["days"], data["today"])
    total = sum(data["days"].values())
    lr = s["longest_range"]
    cr = s["current_range"]
    cols = [
        (fmt(total), "contributions", f'since {short(data["created"])}'),
        (str(s["current"]), "current streak", f"{short(cr[0], False)} – {short(cr[1], False)}" if s["current"] else "starts with the next commit"),
        (str(s["longest"]), "longest streak", f"{short(lr[0], False)} – {short(lr[1])}" if lr[0] else "—"),
    ]
    body = [text(28, 40, "ACTIVITY", 11, t["faint"], cls="m", extra='letter-spacing="1.5"'),
            text(w - 28, 40, f'updated {short(data["today"])}', 11, t["faint"], cls="m", anchor="end")]
    cw = (w - 56) / 3
    for i, (big, label, sub) in enumerate(cols):
        x = 28 + i * cw
        if i:
            body.append(f'<line x1="{x - 14}" y1="62" x2="{x - 14}" y2="128" stroke="{t["border"]}"/>')
        unit = "" if i == 0 else (" day" if big == "1" else " days")
        body.append(f'<text x="{x}" y="98" font-size="40" font-weight="700" fill="{t["fg"]}" letter-spacing="-1.5">{escape(big)}'
                    f'<tspan font-size="15" font-weight="500" fill="{t["muted"]}" letter-spacing="0">{unit}</tspan></text>')
        body.append(text(x, 118, label, 13, t["fg2"]))
        body.append(text(x, 136, sub, 11, t["faint"], cls="m"))
    # 52-week bars
    today = dt.date.fromisoformat(data["today"])
    weeks = []
    for k in range(52, 0, -1):
        wk_end = today - dt.timedelta(days=7 * (k - 1))
        weeks.append(sum(data["days"].get((wk_end - dt.timedelta(days=j)).isoformat(), 0) for j in range(7)))
    peak = max(weeks) or 1
    bw, gap, bx, by, bh = (w - 56 - 51 * 3) / 52, 3, 28, 210, 46
    for i, v in enumerate(weeks):
        hh = max(2, bh * math.sqrt(v / peak)) if v else 2
        op = .25 + .75 * (v / peak) ** .5 if v else .18
        body.append(f'<rect x="{bx + i * (bw + gap):.1f}" y="{by - hh:.1f}" width="{bw:.1f}" height="{hh:.1f}" rx="1.5" fill="{t["fg"]}" fill-opacity="{op:.2f}"/>')
    body.append(text(28, 238, "last 52 weeks", 11, t["faint"], cls="m"))
    mini = [("commits", data["commits"]), ("pull requests", data["prs"]), ("issues", data["issues"]),
            ("public repos", data["repos"]), ("stars", data["stars"])]
    x = w - 28
    for label, v in reversed(mini):
        s_ = f"{fmt(v)} {label}"
        body.append(text(x, 238, s_, 11, t["muted"], cls="m", anchor="end"))
        x -= len(s_) * 6.7 + 22
    return svg(w, h, "".join(body), t, f"{total} contributions, longest streak {s['longest']} days")


def lang_card(data, t):
    w, h = 410, 268
    score = {k: sum(math.sqrt(b) for b in v) for k, v in data["langs"].items() if k not in NOISE}
    tot = sum(score.values()) or 1
    top = sorted(score.items(), key=lambda kv: -kv[1])[:6]
    body = [text(24, 40, "LANGUAGES", 11, t["faint"], cls="m", extra='letter-spacing="1.5"'),
            text(w - 24, 40, "public repos", 11, t["faint"], cls="m", anchor="end")]
    for i, (name, v) in enumerate(top):
        y = 76 + i * 31
        pct = v / tot * 100
        body.append(text(24, y, name, 13, t["fg2"]))
        body.append(text(w - 24, y, f"{pct:.1f}%", 12, t["muted"], cls="m", anchor="end"))
        body.append(f'<rect x="24" y="{y + 8}" width="{w - 48}" height="4" rx="2" fill="{t["line"]}"/>')
        body.append(f'<rect x="24" y="{y + 8}" width="{max(4, (w - 48) * pct / (top[0][1] / tot * 100)):.1f}" height="4" rx="2" fill="{t["fg"]}" fill-opacity="{1 - i * .12:.2f}"/>')
    return svg(w, h, "".join(body), t, "Top languages: " + ", ".join(n for n, _ in top))


TROPHY = "M-9 -11h18v5a9 9 0 0 1-18 0zM-9 -9h-4a4 4 0 0 0 4 6M9 -9h4a4 4 0 0 1-4 6M0 3v5M-6 12h12M-4 8h8v4h-8z"


def rank(v, steps):
    for r, th in zip("SAB C".replace(" ", ""), steps):
        if v >= th:
            return r, None
    return "–", steps[-1]


def trophy_card(data, t):
    w, h = 410, 268
    s = streaks(data["days"], data["today"])
    items = [("Contributions", sum(data["days"].values()), (2000, 1000, 500, 100)),
             ("Commits", data["commits"], (2000, 1000, 300, 50)),
             ("Longest streak", s["longest"], (100, 30, 14, 7)),
             ("Public repos", data["repos"], (50, 20, 10, 3)),
             ("Stars", data["stars"], (100, 30, 10, 1)),
             ("Pull requests", data["prs"], (100, 30, 10, 1))]
    body = [text(24, 40, "TROPHIES", 11, t["faint"], cls="m", extra='letter-spacing="1.5"'),
            text(w - 24, 40, "S · A · B · C", 11, t["faint"], cls="m", anchor="end")]
    tw, th_ = (w - 48 - 16) / 3, 92
    for i, (name, v, steps) in enumerate(items):
        x, y = 24 + (i % 3) * (tw + 8), 58 + (i // 3) * (th_ + 10)
        r, nxt = rank(v, steps)
        on = nxt is None
        body.append(f'<rect x="{x:.1f}" y="{y}" width="{tw:.1f}" height="{th_}" rx="10" fill="none" stroke="{t["border"]}"/>')
        body.append(f'<path d="{TROPHY}" transform="translate({x + 22:.1f} {y + 28}) scale(.8)" fill="none" '
                    f'stroke="{t["fg"] if on else t["faint"]}" stroke-width="1.6" stroke-linejoin="round"/>')
        body.append(text(x + tw - 14, y + 36, r, 22, t["fg"] if on else t["faint"], 700, anchor="end"))
        body.append(text(x + 14, y + 64, fmt(v), 16, t["fg"], 650))
        body.append(text(x + 14, y + 81, name.lower(), 10.5, t["muted"], cls="m"))
    return svg(w, h, "".join(body), t, "Trophies")


def render_dynamic(out, data):
    os.makedirs(out, exist_ok=True)
    for mode, t in THEMES.items():
        write(out, f"stats-{mode}.svg", stats_card(data, t))
        write(out, f"languages-{mode}.svg", lang_card(data, t))
        write(out, f"trophies-{mode}.svg", trophy_card(data, t))


def write(out, name, content):
    with open(os.path.join(out, name), "w", encoding="utf-8") as f:
        f.write(content)


if __name__ == "__main__":
    kind, out = sys.argv[1], sys.argv[2]
    if kind == "static":
        render_static(out)
    else:
        if "--data" in sys.argv:
            with open(sys.argv[sys.argv.index("--data") + 1]) as f:
                data = json.load(f)
        else:
            token = os.environ.get("GH_TOKEN")
            if not token:
                raise SystemExit("GH_TOKEN is not set")
            data = collect(token)
        render_dynamic(out, data)
