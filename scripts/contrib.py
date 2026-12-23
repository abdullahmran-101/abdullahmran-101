#!/usr/bin/env python3
"""Self-hosted contribution graph: assets/contributions.svg (same terminal style as the rest of the README).
Run by .github/workflows/contributions.yml with a token; run locally with GITHUB_TOKEN set.
With no token it writes an empty placeholder so the README image never breaks."""
import json, os, sys, urllib.request, datetime as dt
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import C, W, SERIF, LN, DOT, WH, KEY, SZ, OUT, USER, PAD, MUTED, card, heading, page, about_card, stack_card, pipeline_card, contact_card, TITLE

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
    step = (W - 2 * PAD) / max(len(weeks), 53)
    cell, top = step - 3.2, 144
    H = int(top + 7 * step + 128)
    c = card(H, "Contribution graph" + (" (updates daily)" if placeholder else f": {total} contributions in the last year"))
    heading(c, "04", "Contributions", "LAST 12 MONTHS")
    last_m, last_x = None, -99
    for wi, wk in enumerate(weeks):
        x = PAD + wi * step
        for day in wk["contributionDays"]:
            lv = day["contributionLevel"]
            c.rect(x, top + day_idx(day) * step, cell, cell, "#21262D" if lv == "NONE" else LEVELS[lv], 2.5)
        mon = dt.date.fromisoformat(wk["contributionDays"][0]["date"]).strftime("%b")
        if mon != last_m:
            if x - last_x > 34 and wi < len(weeks) - 2: c.text(x, top - 10, mon.upper(), 10, MUTED); last_x = x
            last_m = mon
    y = top + 7 * step + 20
    c.rect(PAD, y, W - 2 * PAD, 1, LN)
    if placeholder:
        c.text(PAD, y + 40, "Run the Contributions workflow once (Actions tab) to fill this in.", SZ, MUTED)
    else:
        days = [d for wk in weeks for d in wk["contributionDays"]]
        best, _ = streaks(days)
        items = [(str(total), "CONTRIBUTIONS"), (str(sum(d["contributionCount"] > 0 for d in days)), "ACTIVE DAYS"),
                 (f"{best} days", "LONGEST STREAK"), (str(max(d["contributionCount"] for d in days)), "BEST DAY")]
        for i, (v, k) in enumerate(items):
            x = PAD + i * (W - 2 * PAD) / 4
            c.text(x, y + 46, v, 28, WH, TITLE); c.text(x, y + 68, k, 10.5, MUTED, track=.12)
    return c


def compose(contrib):
    return page([about_card(), stack_card(), pipeline_card(), contrib, contact_card()])


def day_idx(day):
    return (dt.date.fromisoformat(day["date"]).weekday() + 1) % 7      # Sunday = 0


def placeholder_weeks():
    start = dt.date(2026, 1, 4)
    return [{"contributionDays": [{"date": (start + dt.timedelta(days=7 * w + d)).isoformat(), "contributionCount": 0, "contributionLevel": "NONE"} for d in range(7)]} for w in range(53)]


def main():
    token, user = os.environ.get("GITHUB_TOKEN"), os.environ.get("GH_USER", USER)
    target = OUT / "page.svg"
    if os.environ.get("CONTRIB_DEMO"):                    # local layout test only
        import random; random.seed(3); wk = placeholder_weeks()
        for w in wk:
            for d in w["contributionDays"]:
                n = random.choice([0, 0, 0, 1, 2, 4, 7, 12]); d["contributionCount"] = n
                d["contributionLevel"] = list(LEVELS)[0 if n == 0 else 1 if n < 2 else 2 if n < 4 else 3 if n < 8 else 4]
        target = Path(os.environ["CONTRIB_DEMO"]); svg = compose(render(sum(d["contributionCount"] for w in wk for d in w["contributionDays"]), wk))
    elif token:
        total, weeks = fetch(user, token); svg = compose(render(total, weeks))
    else:
        svg = compose(render(0, placeholder_weeks(), True))
    target.write_text(svg, encoding="utf-8"); print("wrote", target)


if __name__ == "__main__":
    main()
