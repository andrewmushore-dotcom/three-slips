import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import streamlit as st
from update import LEAGUES, MY_BOOKS

st.set_page_config(page_title="Three Slips", page_icon="⚽", layout="wide")
f = Path(__file__).parent / "data" / "slips.json"
weeks = json.loads(f.read_text())["weeks"] if f.exists() else []
when = lambda s, fmt="%a %b %d, %H:%M": datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(ZoneInfo("America/Toronto")).strftime(fmt)
name = lambda x: "Draw" if x["side"] == "draw" else f"{x[x['side']]} to win"


def card(s):
    with st.container(border=True):
        st.subheader(f"{s['target']} slip at {s['odds']:.2f}")
        if s["value"]:
            st.success("Passes the value test")
        else:
            st.warning("For fun only. No value found.")
        st.write(f"All legs at **{MY_BOOKS.get(s['book'], s['book'])}**")
        for x in s["legs"]:
            r = x.get("result")
            mark = "" if not r else " (void)" if r == "void" else " (won)" if r == x["side"] else " (lost)"
            st.markdown(f"**{name(x)}** at {x['odds']:.2f}{mark}  \n{x['home']} v {x['away']}  \n{LEAGUES.get(x['league'], '')}, {when(x['kickoff'])}")
        st.write(f"Chance it lands: **1 in {1 / s['chance']:.1f}**")
        st.write(f"Expected return per \\$100: **{'+' if s['edge'] >= 0 else '−'}\\${abs(s['edge']) * 100:.2f}**")


st.title("Three slips a week")
now, rec, how = st.tabs(["This week", "Record", "How it works"])
with now:
    if not weeks:
        st.info("The first slips appear after Friday's update.")
    else:
        w = weeks[0]
        st.caption(f"Made {when(w['made'])} Toronto time from {w['matches']} matches. Check the odds and team news before betting. If a price has dropped, skip the slip.")
        have = [b for b in MY_BOOKS if b in w.get("books", {})]
        pick = st.selectbox("Bookmaker", ["Best this week"] + [MY_BOOKS[b] for b in have])
        show = w["slips"] if pick == "Best this week" else w["books"][next(b for b in have if MY_BOOKS[b] == pick)]
        if not show:
            st.info("No slips fit this week.")
        elif not any(s["value"] for s in show):
            st.write("**Nothing passes the value test here, so the best bet is no bet.** That is normal: in testing, only about one week in four since 2019 had a slip that passed.")
        for col, s in zip(st.columns(3), show):
            with col:
                card(s)
with rec:
    slips = [s for w in weeks for s in w["slips"]]
    for title, group in (("Slips that passed the value test", [s for s in slips if s["value"]]), ("For-fun slips", [s for s in slips if not s["value"]])):
        st.subheader(title)
        done = [s for s in group if s["status"] in ("won", "lost")]
        if not done:
            st.write("No settled slips yet.")
            continue
        profit = sum(s["returned"] for s in done) - len(done)
        a, b, c = st.columns(3)
        a.metric("Won", f"{sum(s['status'] == 'won' for s in done)} of {len(done)}")
        b.metric("Wins expected", f"{sum(s['chance'] for s in done):.1f}")
        c.metric("Profit at $10 a slip", f"{'−' if profit < 0 else ''}${abs(profit) * 10:.2f}")
    late = [x for s in slips for x in s["legs"] if "late_chance" in x]
    if late:
        st.write(f"**Price check:** {sum(x['odds'] * x['late_chance'] > 1 for x in late)} of {len(late)} legs still beat the fair price at the last look before kickoff. This shows whether the method works sooner than wins and losses do.")
    for w in weeks:
        for s in w["slips"]:
            st.write(f"{when(w['made'], '%b %d')}: {s['target']} at {s['odds']:.2f}, {s['status']}. " + "; ".join(name(x) for x in s["legs"]))
with how:
    st.markdown("""
- **Fair chance** comes from Pinnacle's odds with its margin removed. Its prices are among the most accurate, and in testing nothing we added improved on the market, including form, home advantage, rest and head-to-head.
- **A leg has value** when your bookmaker pays more than that fair chance deserves.
- **Every slip stays at one bookmaker,** because that is the only way to place a parlay.
- **A slip passes** when no leg is below fair price and the whole slip is at least 3% in your favour.
- **Only match-winner bets** are used, because those are what was tested.

**What to expect:** measured against closing odds since 2019, passing slips were worth about +\\$1.30 per \\$100, give or take \\$1.90. Playing three slips every week regardless was worth about −\\$0.20. The test used three large UK and European bookmakers, so results with Ontario ones may differ. Treat this as break-even fun, not income.

**Staking:** the same small amount each time. Never raise it to win back losses.
""")
st.divider()
st.caption("For adults of legal betting age (19 in Ontario). If betting stops being fun, ConnexOntario is free at any hour: 1-866-531-2600.")
