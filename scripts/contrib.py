#!/usr/bin/env python3
"""Self-hosted contribution graph: assets/contributions.svg (same terminal style as the rest of the README).
Run by .github/workflows/contributions.yml with a token; run locally with GITHUB_TOKEN set.
With no token it writes an empty placeholder so the README image never breaks."""
import json, os, sys, urllib.request, datetime as dt
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import C, W, MONO, DISP, BG2, PN, LN, KEY, VAL, TXT, DOT, GRN, WH, hdr, SZ, ADV, OUT, USER

LEVELS = {"NONE": "#161B22", "FIRST_QUARTILE": "#0E4429", "SECOND_QUARTILE": "#006D32", "THIRD_QUARTILE": "#26A641", "FOURTH_QUARTILE": "#39D353"}
Q = """query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount contributionLevel}}}}}}"""


def fetch(user, token):
    req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": Q, "variables": {"u": user}}).encode(),
                                 {"Authorization": f"bearer {token}", "Content-Type": "application/json", "User-Agent": "readme-contrib"})
    d = json.load(urllib.request.urlopen(req, timeout=30))
    cal = d["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    return cal["totalContributions"], cal["weeks"]


def streaks(days):
    best = cur = 0
    for d in days:
        cur = cur + 1 if d["contributionCount"] > 0 else 0
        best = max(best, cur)
    now = 0
    for d in reversed(days):
        if d["contributionCount"] > 0: now += 1
        elif d is days[-1]: continue          # today may still be empty
        else: break
    return best, now


def render(total, weeks, placeholder=False):
    pad, step, cell = 44, 14.4, 11.4
    top = 96
    H = top + 7 * step + 78
    c = C(W, H, "Contribution graph" + (" (updates daily)" if placeholder else f": {total} contributions in the last year"), bg=BG2)
    c.frame(24, 14, W - 48, H - 28, LN, 14, 1, PN)
    hdr(c, "Contributions", "updates daily · GitHub Actions" if placeholder else f"{total} in the last year")
    x0 = pad + 6
    last_m = None
    for wi, wk in enumerate(weeks):
        x = x0 + wi * step
        m0 = c.mark()
        for di, day in enumerate(wk["contributionDays"]):
            c.rect(x, top + day_idx(day) * step, cell, cell, LEVELS[day["contributionLevel"]], 2.5)
        c.reveal(m0, wi * .03)
        mon = dt.date.fromisoformat(wk["contributionDays"][0]["date"]).strftime("%b")
        if mon != last_m and wi < len(weeks) - 2:
            c.text(x, top - 10, mon.upper(), 10, DOT); last_m = mon
    y2 = top + 7 * step + 34
    days = [d for wk in weeks for d in wk["contributionDays"]]
    if placeholder:
        c.text(pad, y2, "Run the Contributions workflow once (Actions tab) to fill this in.", SZ, DOT)
    else:
        best, now = streaks(days)
        busiest = max(days, key=lambda d: d["contributionCount"])
        items = [("total", str(total)), ("current streak", f"{now} d"), ("longest streak", f"{best} d"), ("best day", str(busiest["contributionCount"]))]
        x = pad
        for k, v in items:
            w1 = c.text(x, y2, k + ":", SZ, KEY); w2 = c.text(x + w1 + ADV, y2, v, SZ, VAL); x += w1 + w2 + ADV * 4
    lx = W - pad
    for lv in reversed(list(LEVELS.values())):
        lx -= 15; c.rect(lx, y2 - 11, 11.4, 11.4, lv, 2.5)
    lx -= 8; c.text(lx, y2 - 1, "more", 10, DOT, anchor="end")
    c.text(pad + 0, y2 + 0, "", 1, DOT)
    return c.render()


def day_idx(day):
    return (dt.date.fromisoformat(day["date"]).weekday() + 1) % 7      # Sunday = 0


def placeholder_weeks():
    start = dt.date(2026, 1, 4)
    return [{"contributionDays": [{"date": (start + dt.timedelta(days=7 * w + d)).isoformat(), "contributionCount": 0, "contributionLevel": "NONE"} for d in range(7)]} for w in range(53)]


def main():
    token, user = os.environ.get("GITHUB_TOKEN"), os.environ.get("GH_USER", USER)
    target = OUT / "contributions.svg"
    if os.environ.get("CONTRIB_DEMO"):                    # local layout test only
        import random; random.seed(3); wk = placeholder_weeks()
        for w in wk:
            for d in w["contributionDays"]:
                n = random.choice([0, 0, 0, 1, 2, 4, 7, 12]); d["contributionCount"] = n
                d["contributionLevel"] = list(LEVELS)[0 if n == 0 else 1 if n < 2 else 2 if n < 4 else 3 if n < 8 else 4]
        target = Path(os.environ["CONTRIB_DEMO"]); svg = render(sum(d["contributionCount"] for w in wk for d in w["contributionDays"]), wk)
    elif token:
        total, weeks = fetch(user, token); svg = render(total, weeks)
    else:
        svg = render(0, placeholder_weeks(), True)
    target.write_text(svg, encoding="utf-8"); print("wrote", target)


if __name__ == "__main__":
    main()
