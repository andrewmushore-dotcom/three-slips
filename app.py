import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import streamlit as st
from engine import MIN_SLIP_EDGE, TYPES

st.set_page_config(page_title="Three Slips", page_icon="⚽", layout="wide")
f = Path(__file__).parent / "data" / "slips.json"
weeks = [w for w in (json.loads(f.read_text())["weeks"] if f.exists() else []) if w.get("v") == 2]
when = lambda s, fmt="%a %b %d, %H:%M": datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(ZoneInfo("America/Toronto")).strftime(fmt)
money = lambda v: f"{'−' if v < 0 else '+'}\\${abs(v):.2f}"


def card(s, made):
    with st.container(border=True):
        st.subheader(f"{s['target']} slip at {s['odds']:.2f}")
        if s["value"]:
            st.success("Passes the value test")
        else:
            st.warning("For fun only. Not enough value.")
        for x in s["legs"]:
            mark = f" ({x['result']})" if x.get("result") else ""
            st.markdown(f"**{x['label']}** at {x['odds']:.2f}{mark}  \n{x['home']} v {x['away']}  \n{x['league']}, {when(x['kickoff'])}  \nFair price {1 / x['chance']:.2f}")
        st.write(f"Chance it lands: **1 in {1 / s['chance']:.1f}**")
        st.write(f"Expected return per \\$100: **{money(s['edge'] * 100)}**")
        st.write(f"Worth it only at **{(1 + MIN_SLIP_EDGE) / s['chance']:.2f} or higher** on your bet365 slip.")
        mine = st.number_input("Total odds bet365 shows you", min_value=1.01, value=None, step=0.05, placeholder="e.g. 4.60", key=f"{made}{s['target']}")
        if mine:
            e = mine * s["chance"] - 1
            st.write(f"At {mine:.2f}, expected return is **{money(e * 100)}** per \\$100. " + ("Passes." if e >= MIN_SLIP_EDGE else "Doesn't pass."))


st.title("Three slips a week, priced at bet365")
now, rec, how = st.tabs(["This week", "Record", "How it works"])
with now:
    if not weeks:
        st.info("The first bet365 slips appear after the next update.")
    else:
        w = weeks[0]
        st.caption(f"Made {when(w['made'])} Toronto time. Compared {w['compared']} bet365 prices across {w['matches']} matches. Ontario prices can differ, so check yours, and the team news, before betting.")
        if not any(s["value"] for s in w["slips"]):
            st.write("**Nothing passes the value test this week, so the best bet is no bet.** That is normal.")
        for col, s in zip(st.columns(3), w["slips"]):
            with col:
                card(s, w["made"])
        if w.get("best"):
            st.subheader("Best single prices this week")
            st.dataframe([{"Bet": x["label"], "Match": f"{x['home']} v {x['away']}", "Type": TYPES[x["type"]], "bet365": f"{x['odds']:.2f}",
                           "Fair price": f"{1 / x['chance']:.2f}", "Return per $100": f"+${x['edge'] * 100:.2f}"} for x in w["best"]], hide_index=True, width="stretch")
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
    legs = list({(x["event"], x["market"], x["outcome"]): x for s in slips for x in s["legs"]}.values())
    rows = []
    for t, name in TYPES.items():
        d = [x for x in legs if x["type"] == t and x.get("result") in ("won", "lost")]
        late = [x for x in legs if x["type"] == t and "late_chance" in x]
        if d or late:
            rows.append({"Bet type": name, "Legs settled": len(d), "Won": sum(x["result"] == "won" for x in d), "Wins expected": f"{sum(x['chance'] for x in d):.1f}",
                         "Still good value before kickoff": f"{sum(x['odds'] * x['late_chance'] > 1 for x in late)} of {len(late)}"})
    if rows:
        st.subheader("By bet type")
        st.write("The last column shows whether a bet type is worth keeping sooner than wins and losses do.")
        st.dataframe(rows, hide_index=True, width="stretch")
    for w in weeks:
        for s in w["slips"]:
            st.write(f"{when(w['made'], '%b %d')}: {s['target']} at {s['odds']:.2f}, {s['status']}. " + "; ".join(x["label"] for x in s["legs"]))
with how:
    st.markdown("""
- **Fair price** comes from Pinnacle's odds with its margin removed. Its prices are among the most accurate.
- **Bet types compared:** match result, match goals, both teams to score, team goals, match corners and team corners.
- **A leg has value** when bet365 pays more than the fair price. A gap over 8% is ignored, because it is usually a wrong or old price.
- **One leg per match,** because bets in the same match affect each other.
- **A slip passes** when no leg is below fair price and the whole slip is at least 3% in your favour.

**What was tested:** bet365's match result and over/under 2.5 goals prices, from 2019 to 2025. Measured against closing odds, slips that passed were worth about +\\$1.90 per \\$100, give or take \\$3.10, and turned up in 45 of 240 weeks. Three slips every week regardless were worth about −\\$0.40. Neither is a proven profit.

**What wasn't:** team goals, both teams to score and corners, because no past odds were available. The Record tab tracks each type so we can find out.

**Staking:** the same small amount each time. Never raise it to win back losses.
""")
st.divider()
st.caption("For adults of legal betting age (19 in Ontario). If betting stops being fun, ConnexOntario is free at any hour: 1-866-531-2600.")
