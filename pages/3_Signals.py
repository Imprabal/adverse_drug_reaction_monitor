import streamlit as st
import pandas as pd
import plotly.express as px
from utils.data import load_all
from utils.signals import compute_prr
from utils.mapping import to_generic
from utils.openfda import known_side_effects

st.title("🚨 Detected Signals")
st.write("A **signal** is a drug-symptom pair reported far more often than "
         "for other drugs (PRR). Each signal is then checked against openFDA's "
         "known reactions for that drug.")

df = load_all()
if df.empty:
    st.warning("No data available.")
    st.stop()

st.sidebar.header("Detection settings")
min_cases = st.sidebar.slider("Minimum cases", 3, 20, 5)
prr_thr = st.sidebar.slider("PRR threshold", 1.5, 6.0, 2.0, 0.5)


@st.cache_data(show_spinner=False, ttl=86400)
def known_set(generic: str):
    _, us_name = to_generic(generic)
    return {term for term, _ in known_side_effects(us_name)}


res = compute_prr(df, min_cases)
sig = res[(res["prr"] >= prr_thr) & (res["chi2"] >= 4) & (res["prr_lower"] > 1)].copy()

if sig.empty:
    st.info("No signals at these settings. Try lowering the thresholds.")
    st.stop()


def status(row):
    known = known_set(row["generic_name"])
    if not known:
        return "No reference data"
    return "Known" if row["symptom"] in known else "⚠️ Possible new signal"


with st.spinner("Comparing with openFDA..."):
    sig["status"] = sig.apply(status, axis=1)

order = {"⚠️ Possible new signal": 0, "No reference data": 1, "Known": 2}
sig = sig.sort_values(by=["status", "prr"], key=lambda s: s.map(order) if s.name == "status" else -s)

m1, m2, m3 = st.columns(3)
m1.metric("Signals found", len(sig))
m2.metric("Possible new", int((sig["status"] == "⚠️ Possible new signal").sum()))
m3.metric("Already known", int((sig["status"] == "Known").sum()))

st.dataframe(sig.rename(columns={
    "generic_name": "Drug", "symptom": "Symptom", "cases": "Cases",
    "prr": "PRR", "prr_lower": "PRR 95% CI (lower)", "chi2": "Chi²",
    "status": "Status"}), hide_index=True)

# ---- Drill-down ----
st.subheader("Investigate a signal")
labels = [f"{r.generic_name} → {r.symptom}" for r in sig.itertuples()]
choice = st.selectbox("Pick a signal", labels)
drug, symptom = choice.split(" → ")
sub = df[(df["generic_name"] == drug) & (df["symptom"] == symptom)]

d1, d2 = st.columns(2)
d1.plotly_chart(px.bar(sub["location"].value_counts().reset_index(),
                       x="location", y="count", title="By city"))
ag = sub["age_group"].value_counts().reindex(
    ["0-17", "18-30", "31-45", "46-60", "60+"]).fillna(0).reset_index()
ag.columns = ["age_group", "count"]
d2.plotly_chart(px.bar(ag, x="age_group", y="count", title="By age group"))

weekly = sub.groupby(pd.Grouper(key="created_at", freq="W")).size().reset_index(name="reports")
st.plotly_chart(px.line(weekly, x="created_at", y="reports", markers=True,
                        title="Weekly reports"))

st.caption("PRR flags statistical disproportionality, not proven causation. "
           "openFDA counts are reports, not confirmed side effects. "
           "Demo data is simulated.")
