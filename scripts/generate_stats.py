#!/usr/bin/env python3
"""Generates self-hosted stats cards (no third-party widget servers) into assets/generated/.

  GH_TOKEN=... python3 scripts/generate_stats.py            # real data
  python3 scripts/generate_stats.py --mock                  # fake data, for previewing
  python3 scripts/generate_stats.py --placeholder           # "not generated yet" cards

Token: a classic PAT with  read:user, repo, read:org  gives private repos, private
contributions and organization data. The default Actions GITHUB_TOKEN only sees public data.
"""
import json, os, sys, urllib.request, datetime as dt
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from svgtext import INTER, INTER_BOLD, MONO, text

OUT = Path(__file__).parent.parent / "assets" / "generated"
LOGIN = os.environ.get("PROFILE_USER") or os.environ.get("GITHUB_REPOSITORY_OWNER") or "aarushsoodjmi-max"

BG, BORDER = ("#0b0820", "#14122e"), "#8b5cf6"
FG, MUTED, ACCENT, ACCENT2 = "#e0e7ff", "#a5b4fc", "#c084fc", "#67e8f9"
FALLBACK_COLORS = ["#c084fc", "#67e8f9", "#f0abfc", "#a5b4fc", "#86efac", "#fbbf24", "#fb7185", "#94a3b8"]

QUERY = """
query($login:String!){ user(login:$login){
  name followers{totalCount}
  repositories(ownerAffiliations:OWNER,isFork:false,first:100){ totalCount nodes{
    name stargazerCount isPrivate
    languages(first:8,orderBy:{field:SIZE,direction:DESC}){ edges{ size node{ name color } } } } }
  pullRequests{totalCount}
  issues{totalCount}
  contributionsCollection{
    totalCommitContributions totalPullRequestContributions totalIssueContributions
    totalPullRequestReviewContributions restrictedContributionsCount
    contributionCalendar{ totalContributions weeks{ contributionDays{ date contributionCount } } }
    commitContributionsByRepository(maxRepositories:100){ repository{ owner{ login } } contributions{ totalCount } } }
  organizations(first:20){ nodes{ login name
    repositories(first:100,isFork:false){ totalCount nodes{ stargazerCount } } } }
} }"""


# ---------------------------------------------------------------- data
def fetch(token):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode(),
        headers={"Authorization": f"bearer {token}", "User-Agent": "profile-stats"},
    )
    with urllib.request.urlopen(req, timeout=60) as r:
        body = json.load(r)
    if body.get("errors") and not body.get("data", {}).get("user"):
        raise SystemExit(f"GitHub API error: {body['errors']}")
    return body["data"]["user"]


def streaks(days):
    days = sorted(days)
    longest = cur = run = 0
    for _, n in days:
        run = run + 1 if n else 0
        longest = max(longest, run)
    # current streak: walk back from today (today may still be empty)
    for i, (_, n) in enumerate(reversed(days)):
        if n:
            cur += 1
        elif i == 0:
            continue
        else:
            break
    return cur, longest


def summarize(u):
    cc = u["contributionsCollection"]
    repos = u["repositories"]["nodes"]
    days = [(d["date"], d["contributionCount"]) for w in cc["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
    cur, longest = streaks(days)

    langs = defaultdict(lambda: [0, None])
    for r in repos:
        for e in r["languages"]["edges"]:
            langs[e["node"]["name"]][0] += e["size"]
            langs[e["node"]["name"]][1] = e["node"]["color"]

    org_commits = defaultdict(int)
    for c in cc["commitContributionsByRepository"]:
        org_commits[c["repository"]["owner"]["login"]] += c["contributions"]["totalCount"]
    orgs = []
    for o in u["organizations"]["nodes"]:
        orgs.append(dict(
            login=o["login"], name=o["name"] or o["login"],
            repos=o["repositories"]["totalCount"],
            stars=sum(r["stargazerCount"] for r in o["repositories"]["nodes"]),
            commits=org_commits.get(o["login"], 0)))
    orgs.sort(key=lambda o: (-o["commits"], -o["repos"]))

    return dict(
        stars=sum(r["stargazerCount"] for r in repos), repos=u["repositories"]["totalCount"],
        followers=u["followers"]["totalCount"], prs=u["pullRequests"]["totalCount"], issues=u["issues"]["totalCount"],
        commits=cc["totalCommitContributions"] + cc["restrictedContributionsCount"],
        reviews=cc["totalPullRequestReviewContributions"], total=cc["contributionCalendar"]["totalContributions"],
        streak=cur, longest=longest, days=days,
        langs=sorted(((n, s, c) for n, (s, c) in langs.items()), key=lambda x: -x[1]),
        orgs=orgs)


MOCK = dict(stars=12, repos=6, followers=4, prs=9, issues=3, commits=412, reviews=6, total=655, streak=5, longest=23,
            days=[((dt.date(2026, 12, 16) - dt.timedelta(days=370 - i)).isoformat(), (i * 7 % 11) % 6 if i % 9 else 0) for i in range(371)],
            langs=[("Python", 600, "#3572A5"), ("C", 300, "#555555"), ("TypeScript", 220, "#3178c6"), ("Rust", 120, "#dea584"), ("Shell", 60, "#89e051")],
            orgs=[dict(login="180dc", name="180 Degrees Consulting", repos=8, stars=5, commits=88),
                  dict(login="example-org", name="Example Org", repos=3, stars=0, commits=12)])


# ---------------------------------------------------------------- drawing
def k(n):
    return f"{n/1000:.1f}k".replace(".0k", "k") if n >= 10000 else f"{n:,}"

def card(w, h, title, body, desc):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{desc}">
  <title>{desc}</title>
  <defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{BG[0]}"/><stop offset="1" stop-color="{BG[1]}"/></linearGradient></defs>
  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="14" fill="url(#bg)" stroke="{BORDER}" stroke-opacity="0.4"/>
  <circle cx="24" cy="26" r="4" fill="{ACCENT}"/>
  {text(MONO, title, 13, 38, 30, MUTED)}
{body}
</svg>
'''

def stats_card(s):
    items = [("stars", s["stars"]), ("commits · 12 mo", s["commits"]), ("pull requests", s["prs"]),
             ("issues", s["issues"]), ("repositories", s["repos"]), ("followers", s["followers"])]
    b = []
    for i, (label, val) in enumerate(items):
        x, y = 28 + (i % 3) * 156, 82 + (i // 3) * 54
        b.append(text(INTER_BOLD, k(val), 26, x, y, FG))
        b.append(text(INTER, label, 12, x, y + 20, MUTED))
    return card(495, 195, f"github stats · {LOGIN}", "\n".join(b), "GitHub stats")

def lang_card(s):
    langs = s["langs"][:6]
    tot = sum(x[1] for x in langs) or 1
    b, x0, W = [], 28, 439
    b.append(f'<clipPath id="bar"><rect x="{x0}" y="54" width="{W}" height="10" rx="5"/></clipPath><g clip-path="url(#bar)">')
    x = x0
    for i, (n, sz, c) in enumerate(langs):
        w = W * sz / tot
        b.append(f'<rect x="{x:.1f}" y="54" width="{w+0.5:.1f}" height="10" fill="{c or FALLBACK_COLORS[i % 8]}"/>')
        x += w
    b.append("</g>")
    for i, (n, sz, c) in enumerate(langs):
        cx, cy = 28 + (i % 2) * 220, 98 + (i // 2) * 28
        b.append(f'<circle cx="{cx+5}" cy="{cy-4}" r="5" fill="{c or FALLBACK_COLORS[i % 8]}"/>')
        b.append(text(INTER, n, 13, cx + 18, cy, FG))
        b.append(text(INTER, f"{100*sz/tot:.0f}%", 13, cx + 200, cy, MUTED, anchor="end"))
    if not langs:
        b.append(text(INTER, "no language data yet", 14, 28, 100, MUTED))
    return card(495, 195, "top languages", "\n".join(b), "Top languages")

def activity_card(s):
    days = s["days"]
    weeks, cur = [], []
    for d in days:
        cur.append(d[1])
        if len(cur) == 7:
            weeks.append(sum(cur)); cur = []
    if cur: weeks.append(sum(cur))
    weeks = weeks[-52:]
    top = max(weeks + [1])
    b = []
    for x, (v, lab) in zip((28, 28 + 190, 28 + 380), [(s["total"], "contributions · last year"), (s["streak"], "current streak · days"), (s["longest"], "longest streak · days")]):
        b.append(text(INTER_BOLD, k(v), 26, x, 76, FG))
        b.append(text(INTER, lab, 12, x, 96, MUTED))
    gx, gy, gh, bw = 28, 112, 60, 944 / len(weeks)
    for i, v in enumerate(weeks):
        h = max(2, gh * v / top)
        op = 0.25 + 0.75 * v / top
        b.append(f'<rect x="{gx + i*bw:.1f}" y="{gy + gh - h:.1f}" width="{max(bw-3,2):.1f}" height="{h:.1f}" rx="2" fill="{ACCENT}" fill-opacity="{op:.2f}"/>')
    return card(1000, 195, "activity · weekly contributions", "\n".join(b), "Contribution activity")

def orgs_card(s):
    orgs = s["orgs"][:5]
    rows = max(len(orgs), 1)
    h = 96 + rows * 34
    b = []
    for x, lab in ((560, "repos"), (680, "stars"), (800, "commits · 12 mo")):
        b.append(text(INTER, lab, 12, x, 62, MUTED))
    for i, o in enumerate(orgs):
        y = 94 + i * 34
        b.append(f'<circle cx="34" cy="{y-5}" r="5" fill="{FALLBACK_COLORS[i % 8]}"/>')
        b.append(text(INTER_BOLD, o["name"][:30], 14, 50, y, FG))
        b.append(text(INTER, str(o["repos"]), 14, 560, y, FG))
        b.append(text(INTER, str(o["stars"]), 14, 680, y, FG))
        b.append(text(INTER, k(o["commits"]), 14, 800, y, FG))
    if not orgs:
        b.append(text(INTER, "no organizations visible to this token", 14, 28, 96, MUTED))
    return card(1000, h, "organizations", "\n".join(b), "Organization stats")

def placeholder(name):
    body = text(INTER, "stats update on the next workflow run", 14, 28, 100, MUTED)
    return card(495 if name in ("stats", "languages") else 1000, 195, name, body, name)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    if "--placeholder" in sys.argv:
        for n in ("stats", "languages", "activity", "orgs"):
            (OUT / f"{n}.svg").write_text(placeholder(n))
        return print("placeholders written")
    if "--mock" in sys.argv:
        s = MOCK
    else:
        token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
        if not token:
            raise SystemExit("set GH_TOKEN (or use --mock / --placeholder)")
        s = summarize(fetch(token))
    for n, fn in (("stats", stats_card), ("languages", lang_card), ("activity", activity_card), ("orgs", orgs_card)):
        (OUT / f"{n}.svg").write_text(fn(s))
    print("wrote", ", ".join(sorted(p.name for p in OUT.glob("*.svg"))))


if __name__ == "__main__":
    main()
