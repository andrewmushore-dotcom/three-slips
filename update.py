"""Run by GitHub Actions. `python update.py pick` makes the week's slips, `python update.py check` tracks prices and results."""
import json, os, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
import requests
import engine

API = "https://api.the-odds-api.com/v4/sports"
LEAGUES = {"soccer_epl": "Premier League", "soccer_spain_la_liga": "La Liga", "soccer_germany_bundesliga": "Bundesliga",
           "soccer_italy_serie_a": "Serie A", "soccer_france_ligue_one": "Ligue 1"}
# Bookmakers you can bet with. Add or remove keys from the-odds-api.com's bookmaker list.
MY_BOOKS = {"betano_ca_on": "Betano", "betmgm_ca_on": "BetMGM", "betrivers_ca_on": "BetRivers", "pointsbetca": "PointsBet",
            "proline_ca_on": "Proline", "sportsinteraction_ca_on": "Sports Interaction"}
FILE = Path(__file__).parent / "data" / "slips.json"
STAMP = "%Y-%m-%dT%H:%M:%SZ"
ts = lambda s: datetime.strptime(s, STAMP).replace(tzinfo=timezone.utc)


def get(path, **params):
    try:
        r = requests.get(f"{API}/{path}", params={"apiKey": os.environ["ODDS_API_KEY"], **params}, timeout=30)
    except requests.RequestException as e:  # the message can hold the key, so print only its type
        sys.exit(f"Could not reach the odds service ({type(e).__name__})")
    if r.status_code != 200:
        sys.exit(f"Odds service answered {r.status_code} for {path}. 401 means a wrong key or no credits left.")
    print(path, "credits left:", r.headers.get("x-requests-remaining"))
    return r.json()


def pick(db, now):
    if any(w["made"][:10] == now.strftime("%Y-%m-%d") for w in db["weeks"]):
        return print("Slips already made today")
    events = []
    for lg in LEAGUES:
        events += get(f"{lg}/odds", regions="eu,ca", markets="h2h", oddsFormat="decimal", dateFormat="iso",
                      commenceTimeFrom=(now + timedelta(minutes=30)).strftime(STAMP), commenceTimeTo=(now + timedelta(days=4)).strftime(STAMP))
    by_book = {b: engine.slips_for(events, b) for b in MY_BOOKS}
    top = [{**json.loads(json.dumps(s)), "status": "open"} for s in engine.headline(by_book)]
    db["weeks"].insert(0, {"made": now.strftime(STAMP), "matches": len(events), "slips": top,
                           "books": {b: list(s.values()) for b, s in by_book.items() if s}})
    for w in db["weeks"][1:]:
        w.pop("books", None)
    print(len(events), "matches,", len(top), "slips,", sum(s["value"] for s in top), "with value")


def check(db, now):
    live = [s for w in db["weeks"] for s in w["slips"] if s["status"] == "open"]
    legs = [x for s in live for x in s["legs"] if "result" not in x]
    # Latest fair price before kickoff: the best early sign of whether the picks are any good
    for lg in {x["league"] for x in legs if ts(x["kickoff"]) > now}:
        ref = {e["id"]: engine.reference(engine.parse(e)) for e in get(f"{lg}/odds", regions="eu", markets="h2h", oddsFormat="decimal", dateFormat="iso") if ts(e["commence_time"]) > now}
        for x in legs:
            if ref.get(x["event"]):
                x["late_chance"] = round(ref[x["event"]]["p"][engine.OUTCOMES.index(x["side"])], 4)
    results = {}
    for lg in {x["league"] for x in legs if ts(x["kickoff"]) + timedelta(hours=2) < now}:
        for e in get(f"{lg}/scores", daysFrom=3, dateFormat="iso"):
            if e.get("completed") and e.get("scores"):
                s = {x["name"]: int(x["score"]) for x in e["scores"]}
                h, a = s[e["home_team"]], s[e["away_team"]]
                results[e["id"]] = "home" if h > a else "away" if a > h else "draw"
    for s in live:
        engine.settle(s, results, now, lambda k, n: n - ts(k) > timedelta(days=5))
    print(len(live), "slips were open,", sum(s["status"] == "open" for s in live), "still are")


if __name__ == "__main__":
    db = json.loads(FILE.read_text()) if FILE.exists() else {"weeks": []}
    now = datetime.now(timezone.utc)
    {"pick": pick, "check": check}[sys.argv[1]](db, now)
    FILE.parent.mkdir(exist_ok=True)
    FILE.write_text(json.dumps(db, indent=1))
