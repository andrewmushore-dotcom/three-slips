"""Run by GitHub Actions. `python update.py pick` makes the week's slips, `python update.py check` tracks prices and results.
Odds and results come from oddspapi.io. The key is read from the ODDS_API_KEY secret."""
import json, os, sys, time
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path
import requests
import engine

API = "https://api.oddspapi.io/v4"
LEAGUES = {("england", "premier-league"): "Premier League", ("spain", "laliga"): "La Liga", ("germany", "bundesliga"): "Bundesliga",
           ("italy", "serie-a"): "Serie A", ("france", "ligue-1"): "Ligue 1"}
DATA = Path(__file__).parent / "data"
FILE, META = DATA / "slips.json", DATA / "feed.json"
STAMP = "%Y-%m-%dT%H:%M:%SZ"
ts = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00"))


def get(path, ok404=False, soft_fail=False, **params):
    for attempt in range(3):
        time.sleep(2.5)    # the feed asks for a short wait between calls
        try:
            r = requests.get(f"{API}/{path}", params={"apiKey": os.environ.get("ODDS_API_KEY", ""), **params}, timeout=90)
        except requests.RequestException as e:   # the message can hold the key, so print only its type
            print(f"{path}: connection problem ({type(e).__name__})")
            continue
        if r.status_code == 200:
            return r.json()
        if r.status_code == 404 and ok404:
            return []
        if r.status_code != 429:
            break
    else:
        sys.exit(f"Gave up on {path}. Try again later.")
    try:
        code = str((r.json().get("error") or {}).get("code") or r.json().get("code") or "")[:60]
    except Exception:
        code = ""
    if soft_fail:
        print(f"{path}: {r.status_code} {code}")
        return None
    sys.exit(f"The odds feed answered {r.status_code} {code} for {path}. 401 or INVALID_API_KEY means the key is wrong.")


def feed_info():
    """League and market IDs. They don't change, so they are looked up once and saved."""
    if META.exists():
        return json.loads(META.read_text())
    leagues = {str(t["tournamentId"]): LEAGUES[k] for t in get("tournaments", sportId=10)
               if (k := (t.get("categorySlug"), t.get("tournamentSlug"))) in LEAGUES}
    if len(leagues) < len(LEAGUES):
        print("Leagues not found:", set(LEAGUES.values()) - set(leagues.values()))
    if not leagues:
        sys.exit("No leagues found in the feed")
    markets = {}
    for m in get("markets", language="en"):
        k = engine.kind(m)
        if k:
            markets[str(m["marketId"])] = {"kind": list(k), "line": float(m.get("handicap") or 0),
                                           "outcomes": {str(o["outcomeId"]): str(o["outcomeName"]) for o in m["outcomes"]}}
    print("Markets by type:", dict(Counter(m["kind"][0] for m in markets.values())))
    info = {"leagues": leagues, "markets": markets}
    DATA.mkdir(exist_ok=True)
    META.write_text(json.dumps(info))
    return info


def odds(info, book):
    """{fixture: {market: {outcome: price}}} plus the raw fixtures, for matches not started."""
    params = {"tournamentIds": ",".join(info["leagues"]), "language": "en"}
    data = get("odds-by-tournaments", soft_fail=True, bookmaker=book, **params)
    if data is None:
        data = get("odds-by-tournaments", soft_fail=True, bookmakers=book, **params)
    if data is None:
        return {}, {}
    prices, raw = {}, {}
    for f in data if isinstance(data, list) else [data]:
        b = (f.get("bookmakerOdds") or {}).get(book) or {}
        if f.get("statusId") != 0 or b.get("suspended") or b.get("bookmakerIsActive") is False:
            continue
        raw[f["fixtureId"]] = f
        for mid, m in (b.get("markets") or {}).items():
            if mid not in info["markets"] or m.get("marketActive") is False:
                continue
            row = {oid: float(p["price"]) for oid, o in m["outcomes"].items()
                   if (p := (o.get("players") or {}).get("0")) and p.get("active") and (p.get("price") or 0) > 1}
            prices.setdefault(f["fixtureId"], {})[mid] = row
    print(f"{book}: {len(prices)} matches,", dict(Counter(info["markets"][m]["kind"][0] for f in prices.values() for m in f)))
    return prices, raw


def sharp_odds(info):
    prices = odds(info, "pinnacle")[0] or odds(info, "pinnacle+30")[0]
    return prices or sys.exit("No Pinnacle prices came back, so fair chances can't be worked out")


def pick(db, now):
    if any(w["made"][:10] == now.strftime("%Y-%m-%d") for w in db["weeks"]):
        return print("Slips already made today")
    info = feed_info()
    soft, raw = odds(info, "bet365")
    if not soft:
        sys.exit("No bet365 prices came back")
    sharp = sharp_odds(info)
    window = {k: f for k, f in raw.items() if k in soft and now + timedelta(minutes=30) < ts(f["startTime"]) < now + timedelta(days=4)}
    names = {}
    for tid in {str(f["tournamentId"]) for f in window.values()}:
        for f in get("fixtures", ok404=True, tournamentId=tid, **{"from": now.strftime("%Y-%m-%d"), "to": (now + timedelta(days=5)).strftime("%Y-%m-%d")}):
            names[f["fixtureId"]] = (f["participant1Name"], f["participant2Name"])
    fixtures = {k: {"home": names[k][0], "away": names[k][1], "league": info["leagues"][str(f["tournamentId"])],
                    "kickoff": ts(f["startTime"]).strftime(STAMP)} for k, f in window.items() if k in names}
    legs = engine.candidates(fixtures, soft, sharp, info["markets"])
    slips = engine.make_slips(legs)
    by_type = {}
    for x in legs:
        n = by_type.setdefault(x["type"], [0, 0])
        n[0] += 1
        n[1] += x["edge"] >= 0
    print(len(fixtures), "matches. Prices compared and prices at or above fair, by type:", by_type)
    db["weeks"].insert(0, {"v": 2, "made": now.strftime(STAMP), "matches": len(fixtures), "compared": len(legs), "slips": slips,
                           "best": engine.shortlist([x for x in legs if x["edge"] >= 0], 12)})
    for w in db["weeks"][1:]:
        w.pop("best", None)
    print(len(slips), "slips,", sum(s["value"] for s in slips), "with value")


def check(db, now):
    live = [s for w in db["weeks"] for s in w["slips"] if any("result" not in x for x in s["legs"])]   # lost slips too, so every leg gets a result
    legs = [x for s in live for x in s["legs"] if "result" not in x]
    if any(ts(x["kickoff"]) > now for x in legs):   # latest fair price before kickoff
        info = feed_info()
        sharp = sharp_odds(info)
        for x in legs:
            p = engine.fair_market(sharp.get(x["event"], {}).get(x["market"], {}), list(info["markets"][x["market"]]["outcomes"]))
            if x["outcome"] in p and ts(x["kickoff"]) > now:
                x["late_chance"] = round(p[x["outcome"]], 4)
    word = {"WIN": "won", "LOSE": "lost", "PUSH": "void", "CANCELLED": "void"}
    for fid in {x["event"] for x in legs if ts(x["kickoff"]) + timedelta(hours=3) < now}:
        got = get("settlements", ok404=True, soft_fail=True, fixtureId=fid) or {}
        for x in legs:
            if x["event"] == fid:
                r = got.get("markets", {}).get(x["market"], {}).get("outcomes", {}).get(x["outcome"], {}).get("players", {}).get("0", {}).get("result")
                if r in word:
                    x["result"] = word[r]
                elif now - ts(x["kickoff"]) > timedelta(days=5):
                    x["result"] = "void"
    for s in live:
        engine.settle(s)
    print(len(live), "slips needed results,", sum(any("result" not in x for x in s["legs"]) for s in live), "still do")


if __name__ == "__main__":
    db = json.loads(FILE.read_text()) if FILE.exists() else {"weeks": []}
    db["weeks"] = [w for w in db["weeks"] if w.get("v") == 2]   # drops slips from the first version, which had no bet365 prices
    {"pick": pick, "check": check}[sys.argv[1]](db, datetime.now(timezone.utc))
    DATA.mkdir(exist_ok=True)
    FILE.write_text(json.dumps(db, indent=1))
