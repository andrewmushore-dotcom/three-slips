"""Finds three single-bookmaker parlays a week. Rules match the backtest: match-winner market only,
fair chance = Pinnacle's odds with the margin removed (average of all books if Pinnacle is missing)."""
from itertools import combinations
from statistics import mean

TARGETS = [("3/1", 4.0, 5.0), ("5/1", 5.8, 7.5), ("10/1", 10.5, 13.0)]
MIN_CHANCE = 0.20      # ignore longshot legs
MIN_SLIP_EDGE = 0.03   # a "value" slip needs 3%, with no leg below fair price
MAX_ABOVE_AVG = 1.15   # a price this far above average is probably an error
OUTCOMES = ("home", "draw", "away")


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


def parse(event):
    """One Odds API event -> {book key: [home, draw, away]}."""
    books = {}
    for b in event.get("bookmakers", []):
        for m in b.get("markets", []):
            if m.get("key") != "h2h":
                continue
            p = {o["name"]: float(o["price"]) for o in m["outcomes"]}
            row = [p.get(event["home_team"]), p.get("Draw"), p.get(event["away_team"])]
            if all(x and x > 1 for x in row) and 0.97 < sum(1 / x for x in row) < 1.25:
                books[b["key"]] = row
    return books


def reference(books):
    """Fair chances and average odds for a match, or None if too few prices."""
    if len(books) < 4:
        return None
    avg = [mean(b[i] for b in books.values()) for i in range(3)]
    sharp = "pinnacle" in books
    return {"p": fair(books["pinnacle"] if sharp else avg), "avg": avg, "sharp": sharp}


def candidates(events, book):
    legs = []
    for e in events:
        books = parse(e)
        ref = reference(books)
        if not ref or book not in books:
            continue
        for i, side in enumerate(OUTCOMES):
            o, p = books[book][i], ref["p"][i]
            if p < MIN_CHANCE or o > ref["avg"][i] * MAX_ABOVE_AVG:
                continue
            legs.append({"event": e["id"], "league": e["sport_key"], "kickoff": e["commence_time"],
                         "home": e["home_team"], "away": e["away_team"], "side": side, "odds": o,
                         "chance": round(p, 4), "edge": round(o * p - 1, 4), "sharp": ref["sharp"]})
    return sorted(legs, key=lambda x: -x["edge"])


def search(legs):
    out = {}
    for k in (2, 3, 4):
        for combo in combinations(legs[:14], k):
            if len({x["event"] for x in combo}) < k:
                continue
            o = p = 1.0
            for x in combo:
                o *= x["odds"]
                p *= x["chance"]
            for name, lo, hi in TARGETS:
                if lo <= o <= hi and (name not in out or o * p > out[name]["odds"] * out[name]["chance"]):
                    out[name] = {"target": name, "odds": o, "chance": p, "legs": list(combo)}
    return out


def slips_for(events, book):
    """Best slip per target. Prefer one that passes the value test, else the least bad one."""
    legs = candidates(events, book)
    strict, loose = search([x for x in legs if x["edge"] >= 0]), search(legs)
    out = {}
    for name, _, _ in TARGETS:
        s = strict.get(name)
        ok = bool(s and s["odds"] * s["chance"] - 1 >= MIN_SLIP_EDGE)
        s = s if ok else loose.get(name)
        if s:
            out[name] = {**s, "book": book, "value": ok, "edge": round(s["odds"] * s["chance"] - 1, 4),
                         "odds": round(s["odds"], 2), "chance": round(s["chance"], 4)}
    return out


def headline(by_book):
    """Best slip for each target across bookmakers. Every slip stays at one bookmaker."""
    out = []
    for name, _, _ in TARGETS:
        c = [s[name] for s in by_book.values() if name in s]
        if c:
            out.append(max(c, key=lambda x: (x["value"], x["edge"])))
    return out


def settle(slip, results, now_iso, void_after):
    """results: {event id: 'home'|'draw'|'away'}. A match with no score after void_after counts as void."""
    odds, done = 1.0, True
    for leg in slip["legs"]:
        r = results.get(leg["event"]) or leg.get("result")
        if not r and void_after(leg["kickoff"], now_iso):
            r = "void"
        if r:
            leg["result"] = r
        if not r:
            done = False
        elif r == "void":
            continue
        elif r != leg["side"]:
            slip.update(status="lost", returned=0.0)
            return slip
        else:
            odds *= leg["odds"]
    if done:
        void = all(x["result"] == "void" for x in slip["legs"])
        slip.update(status="void" if void else "won", returned=round(odds, 2))
    return slip
