"""Finds three bet365 parlays a week.
Fair chance = Pinnacle's odds with the margin removed. A leg is good when bet365 pays more than that chance deserves."""
from itertools import combinations

TARGETS = [("3/1", 4.0, 5.0), ("5/1", 5.8, 7.5), ("10/1", 10.5, 13.0)]
MIN_CHANCE = 0.20      # ignore longshot legs
MIN_ODDS = 1.20        # ignore legs that add almost nothing
MAX_EDGE = 0.08        # a bigger gap than this is usually a wrong or old price
MIN_SLIP_EDGE = 0.03   # a "value" slip needs 3%, with no leg below fair price
TYPES = {"result": "Match result", "goals": "Match goals", "btts": "Both teams to score", "team_goals": "Team goals",
         "corners": "Match corners", "team_corners": "Team corners"}


def kind(m):
    """Sort a market from the feed into one of our bet types. Returns (type, team) or None."""
    if m.get("sportId") != 10 or m.get("playerProp") or m.get("period") != "fulltime":
        return None
    t, name, line = m.get("marketType", ""), m.get("marketName", "").lower(), float(m.get("handicap") or 0)
    if t == "1x2":
        return "result", 0
    if t == "bothteamsscore" or name == "both teams to score":
        return "btts", 0
    if line % 1 != 0.5:    # half lines only, so a bet can't be refunded or half won
        return None
    return {"totals": ("goals", 0), "teamtotals-team1": ("team_goals", 1), "teamtotals-team2": ("team_goals", 2),
            "totals-corners": ("corners", 0), "teamtotals-corners-team1": ("team_corners", 1),
            "teamtotals-corners-team2": ("team_corners", 2)}.get(t)


def label(m, outcome, home, away):
    k, team = m["kind"]
    if k == "result":
        return {"1": f"{home} to win", "X": "Draw", "2": f"{away} to win"}.get(outcome)
    if k == "btts":
        return f"Both teams to score: {outcome.lower()}"
    unit = "corners" if "corners" in k else "goals"
    line = f"{outcome.lower()} {m['line']:g} {unit}"
    return f"{home if team == 1 else away} {line}" if team else line.capitalize()


def fair(odds):
    """Remove the bookmaker margin (power method, which takes more off longshots)."""
    lo, hi = 0.2, 5.0
    for _ in range(60):
        k = (lo + hi) / 2
        if sum((1 / o) ** k for o in odds) > 1:
            lo = k
        else:
            hi = k
    return [(1 / o) ** lo for o in odds]


def fair_market(prices, outcomes):
    """{outcome id: fair chance}, or {} if Pinnacle doesn't price every side sensibly."""
    if any(o not in prices for o in outcomes):
        return {}
    odds = [prices[o] for o in outcomes]
    return dict(zip(outcomes, fair(odds))) if 0.99 < sum(1 / x for x in odds) < 1.20 else {}


def candidates(fixtures, soft, sharp, markets):
    legs = []
    for fid, f in fixtures.items():
        for mid, m in markets.items():
            mine, ref = soft.get(fid, {}).get(mid), sharp.get(fid, {}).get(mid)
            if not mine or not ref:
                continue
            for oid, p in fair_market(ref, list(m["outcomes"])).items():
                o = mine.get(oid)
                if not o or o < MIN_ODDS or p < MIN_CHANCE or o * p - 1 > MAX_EDGE:
                    continue
                legs.append({**f, "event": fid, "market": mid, "outcome": oid, "type": m["kind"][0],
                             "label": label(m, m["outcomes"][oid], f["home"], f["away"]), "odds": o,
                             "chance": round(p, 4), "edge": round(o * p - 1, 4)})
    return sorted(legs, key=lambda x: -x["edge"])


def shortlist(legs, size=16, per_match=2):
    out, seen = [], {}
    for x in legs:
        if seen.get(x["event"], 0) < per_match:
            seen[x["event"]] = seen.get(x["event"], 0) + 1
            out.append(x)
        if len(out) == size:
            break
    return out


def search(legs):
    out = {}
    for k in (2, 3, 4):
        for combo in combinations(shortlist(legs), k):
            if len({x["event"] for x in combo}) < k:   # one leg per match: same-match bets affect each other
                continue
            o = p = 1.0
            for x in combo:
                o *= x["odds"]
                p *= x["chance"]
            for name, lo, hi in TARGETS:
                if lo <= o <= hi and (name not in out or o * p > out[name]["odds"] * out[name]["chance"]):
                    out[name] = {"target": name, "odds": o, "chance": p, "legs": [dict(x) for x in combo]}
    return out


def make_slips(legs):
    """One slip per target. A match is used in only one slip, so a single bad result can't sink all three."""
    out, used = [], set()
    for name, _, _ in TARGETS:
        free = [x for x in legs if x["event"] not in used]
        s = search([x for x in free if x["edge"] >= 0]).get(name)
        ok = bool(s and s["odds"] * s["chance"] - 1 >= MIN_SLIP_EDGE)
        s = s if ok else search(free).get(name) or search(legs).get(name)
        if s:
            used |= {x["event"] for x in s["legs"]}
            out.append({**s, "value": ok, "edge": round(s["odds"] * s["chance"] - 1, 4), "odds": round(s["odds"], 2),
                        "chance": round(s["chance"], 4), "status": "open"})
    return out


def settle(slip):
    """Uses each leg's result: won, lost or void. A void leg drops out, as it does at a bookmaker."""
    r = [x.get("result") for x in slip["legs"]]
    if "lost" in r:
        slip.update(status="lost", returned=0.0)
    elif all(r):
        odds = 1.0
        for x in slip["legs"]:
            odds *= x["odds"] if x["result"] == "won" else 1
        slip.update(status="void" if set(r) == {"void"} else "won", returned=round(odds, 2))
    return slip
