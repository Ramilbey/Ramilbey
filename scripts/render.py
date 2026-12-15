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


def header(t, mode):
    w, h = 840, 250
    fs, cw = 15, 9.0  # mono size and forced advance per char (textLength)
    x0, y0 = 44, 205
    seg = 5.0
    total = seg * len(PHRASES)
    css = [f"@keyframes blink{{0%,49%{{opacity:1}}50%,100%{{opacity:0}}}}",
           f".caret{{animation:blink 1s step-end infinite}}",
           "@keyframes spin{from{transform:rotate(0)}to{transform:rotate(360deg)}}",
           ".orbit{transform-origin:700px 125px;animation:spin 60s linear infinite}"]
    typed = []
    for i, p in enumerate(PHRASES):
        n = len(p)
        full = n * cw
        a, typed_end = i * seg / total * 100, (i * seg + 0.045 * n) / total * 100
        hold_end = (i * seg + seg - 0.9) / total * 100
        gone = (i * seg + seg - 0.35) / total * 100
        kf = (f"@keyframes t{i}{{0%{{width:0}}{a:.3f}%{{width:0;animation-timing-function:steps({n},end)}}"
              f"{typed_end:.3f}%{{width:{full}px}}{hold_end:.3f}%{{width:{full}px;animation-timing-function:steps({n},end)}}"
              f"{gone:.3f}%{{width:0}}100%{{width:0}}}}")
        kc = (f"@keyframes c{i}{{0%{{opacity:0;transform:translateX(0)}}{a:.3f}%{{opacity:1;transform:translateX(0);animation-timing-function:steps({n},end)}}"
              f"{typed_end:.3f}%{{transform:translateX({full}px)}}{hold_end:.3f}%{{transform:translateX({full}px);animation-timing-function:steps({n},end)}}"
              f"{gone:.3f}%{{opacity:1;transform:translateX(0)}}{min(gone + 0.01, 100):.3f}%{{opacity:0}}100%{{opacity:0}}}}")
        css += [kf, kc, f"#r{i}{{width:0;animation:t{i} {total}s infinite}}", f"#k{i}{{opacity:0;animation:c{i} {total}s infinite}}"]
        typed.append(
            f'<clipPath id="p{i}"><rect id="r{i}" x="{x0 + 20}" y="{y0 - 16}" height="22" width="0"/></clipPath>'
            f'<text class="m" x="{x0 + 20}" y="{y0}" font-size="{fs}" fill="{t["fg2"]}" textLength="{full}" '
            f'lengthAdjust="spacingAndGlyphs" clip-path="url(#p{i})">{escape(p)}</text>'
            f'<g id="k{i}"><rect class="caret" x="{x0 + 21}" y="{y0 - 13}" width="8" height="16" fill="{t["fg"]}"/></g>')
    orbit = "".join(
        f'<circle cx="700" cy="125" r="{r}" fill="none" stroke="{t["ink"]}" stroke-opacity="{op}" stroke-width="1"{dash}/>'
        for r, op, dash in [(150, .07, ""), (112, .09, ' stroke-dasharray="2 6"'), (74, .11, ""), (36, .14, ' stroke-dasharray="1 4"')])
    sat = (f'<g class="orbit"><circle cx="700" cy="13" r="3" fill="{t["ink"]}" fill-opacity=".55"/>'
           f'<circle cx="812" cy="125" r="2" fill="{t["ink"]}" fill-opacity=".35"/>'
           f'<circle cx="700" cy="199" r="2.5" fill="{t["ink"]}" fill-opacity=".45"/></g>')
    grid = (f'<defs><pattern id="g" width="28" height="28" patternUnits="userSpaceOnUse">'
            f'<path d="M28 0H0V28" fill="none" stroke="{t["ink"]}" stroke-opacity=".05"/></pattern>'
            f'<radialGradient id="fade" cx="78%" cy="45%" r="70%"><stop offset="0" stop-color="#fff"/>'
            f'<stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
            f'<mask id="fm"><rect width="{w}" height="{h}" fill="url(#fade)"/></mask>'
            f'<clipPath id="card"><rect x="1" y="1" width="{w-2}" height="{h-2}" rx="13"/></clipPath></defs>'
            f'<g clip-path="url(#card)"><rect width="{w}" height="{h}" fill="url(#g)" mask="url(#fm)"/>{orbit}{sat}</g>')
    body = (f'<style>{"".join(css)}</style>{grid}'
            + text(x0, 58, "~/ramilbey", 13, t["muted"], cls="m")
            + f'<rect x="{x0 + 104}" y="43" width="48" height="21" rx="10.5" fill="none" stroke="{t["border"]}"/>'
            + text(x0 + 128, 58, "doer", 12, t["fg2"], cls="m", anchor="middle")
            + text(x0 - 3, 122, "Ramilbey", 58, t["fg"], 700, extra='letter-spacing="-2"')
            + text(x0, 156, "Full-stack developer. Mobile, backend, web, and the servers they run on.", 16, t["muted"])
            + f'<line x1="{x0}" y1="178" x2="{x0 + 380}" y2="178" stroke="{t["border"]}"/>'
            + text(x0, y0, "›", fs + 2, t["fg"], 700, cls="m")
            + "".join(typed))
    return svg(w, h, body, t, "Ramilbey, full-stack developer")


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
