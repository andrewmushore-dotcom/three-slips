import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import altair as alt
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


STAKE = 10
cash = lambda v: f"{'−' if v < -0.004 else '+' if v > 0.004 else ''}${abs(v):.2f}"
plural = lambda n, w: f"{n} {w}{'' if n == 1 else 's'}"
ended = lambda s: max(x["kickoff"] for x in s["legs"])
slips = [{**s, "made": w["made"]} for w in weeks for s in w["slips"]]


def totals(done):
    profit = sum(s["returned"] - 1 for s in done) * STAKE
    spread = sum(s["chance"] * (1 - s["chance"]) * s["odds"] ** 2 for s in done) ** 0.5
    return {"profit": profit, "roi": profit / (len(done) * STAKE) * 100, "won": sum(s["status"] == "won" for s in done),
            "expected": sum(s["chance"] for s in done), "luck": 1.96 * spread * STAKE}


st.title("Three slips a week, priced at bet365")
settled = [s for s in slips if s["status"] in ("won", "lost")]
if settled:
    t = totals(settled)
    st.write(f"**Record so far:** {t['won']} of {plural(len(settled), 'slip')} won, {cash(t['profit'])} at ${STAKE} a slip. Details are in the Record tab.".replace("$", "\\$"))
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
    st.write("Every slip is saved when it's made and never changed. Results are filled in automatically after the matches.")
    if not slips:
        st.info("The record starts with the first slips.")
    else:
        view = st.radio("Show", ["All slips", "Passed the value test", "For fun only"], horizontal=True)
        group = [s for s in slips if view == "All slips" or s["value"] == (view == "Passed the value test")]
        done = sorted((s for s in group if s["status"] in ("won", "lost")), key=ended)
        waiting = sum(s["status"] == "open" for s in group)
        if not done:
            st.info(f"No results yet. {plural(waiting, 'slip')} waiting.")
        else:
            t = totals(done)
            a, b, c, d = st.columns(4)
            a.metric(f"Profit at ${STAKE} a slip", cash(t["profit"]))
            b.metric("Return per $100 staked", cash(t["roi"]))
            c.metric("Slips won", f"{t['won']} of {len(done)}")
            d.metric("Wins expected", f"{t['expected']:.1f}")
            st.write(f"{plural(waiting, 'slip')} still waiting. Luck alone could easily move the profit by about **\\${t['luck']:.0f}** either way after this many slips, so " +
                     ("it's **too early to judge**." if abs(t["profit"]) < t["luck"] else "this result is **bigger than luck usually explains**."))
            run, line = 0, []
            for i, s in enumerate(done, 1):
                gain = (s["returned"] - 1) * STAKE
                run += gain
                line.append({"n": i, "Running profit": round(run, 2), "Slip": f"{s['target']} at {s['odds']:.2f}", "Result": s["status"], "This slip": cash(gain), "Finished": when(ended(s), "%b %d, %Y")})
            st.subheader("Running profit")
            base = alt.Chart(alt.Data(values=[{"n": 0, "Running profit": 0, "Slip": "Start", "Result": "", "This slip": "", "Finished": ""}] + line))
            x = alt.X("n:Q", title="Slips settled", axis=alt.Axis(tickMinStep=1, grid=False, format="d"))
            plot = base.mark_line(color="#2a78d6", strokeWidth=2).encode(x=x, y=alt.Y("Running profit:Q", title="Profit ($)"))
            dots = base.mark_circle(color="#2a78d6", size=70).encode(x=x, y="Running profit:Q", tooltip=["Slip:N", "Result:N", "This slip:N", alt.Tooltip("Running profit:Q", format="$.2f"), "Finished:N"])
            zero = alt.Chart(alt.Data(values=[{"y": 0}])).mark_rule(color="#8a8a86", strokeDash=[4, 4]).encode(y="y:Q")
            st.altair_chart(zero + plot + dots, width="stretch")
            st.subheader("By target")
            rows = []
            for name in ("3/1", "5/1", "10/1"):
                g = [s for s in done if s["target"] == name]
                if g:
                    t = totals(g)
                    rows.append({"Target": name, "Settled": len(g), "Won": t["won"], "Wins expected": f"{t['expected']:.1f}", "Profit": cash(t["profit"])})
            st.dataframe(rows, hide_index=True, width="stretch")
        legs = list({(x["event"], x["market"], x["outcome"]): x for s in group for x in s["legs"]}.values())
        rows = []
        for t, name in TYPES.items():
            d = [x for x in legs if x["type"] == t and x.get("result") in ("won", "lost")]
            late = [x for x in legs if x["type"] == t and "late_chance" in x]
            if d or late:
                rows.append({"Bet type": name, "Legs settled": len(d), "Won": sum(x["result"] == "won" for x in d), "Wins expected": f"{sum(x['chance'] for x in d):.1f}",
                             "Still good value before kickoff": f"{sum(x['odds'] * x['late_chance'] > 1 for x in late)} of {len(late)}"})
        if rows:
            st.subheader("By bet type")
            st.write("The last column is the best early sign. If most legs of a type are no longer good value by kickoff, the tips for that type aren't working, even if some have won.")
            st.dataframe(rows, hide_index=True, width="stretch")
        st.subheader("Every slip")
        mark = {"won": "✓ ", "lost": "✗ ", "void": "(void) "}
        st.dataframe([{"Made": when(s["made"], "%b %d, %Y"), "Target": s["target"], "Odds": f"{s['odds']:.2f}", "Test": "Passed" if s["value"] else "For fun",
                       "Result": {"open": "Waiting", "void": "Void"}.get(s["status"], s["status"].capitalize()), "Profit": cash((s["returned"] - 1) * STAKE) if s["status"] in ("won", "lost") else "",
                       "Legs": "; ".join(f"{mark.get(x.get('result'), '')}{x['label']} ({x['home']} v {x['away']})" for x in s["legs"])} for s in group], hide_index=True, width="stretch")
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
