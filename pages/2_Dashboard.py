import streamlit as st
import pandas as pd
import plotly.express as px
from utils.data import load_all

st.title("📊 Dashboard")
df = load_all()
if df.empty:
    st.warning("No reports yet. Generate data or submit a report first.")
    st.stop()

# ---- Filters ----
st.sidebar.header("Filters")
drugs = st.sidebar.multiselect("Drug (generic)", sorted(df["generic_name"].unique()))
cities = st.sidebar.multiselect("City", sorted(df["location"].unique()))
ages = st.sidebar.multiselect("Age group", ["0-17", "18-30", "31-45", "46-60", "60+"])
sev = st.sidebar.multiselect("Severity", ["Mild", "Moderate", "Severe"])

f = df.copy()
if drugs: f = f[f["generic_name"].isin(drugs)]
if cities: f = f[f["location"].isin(cities)]
if ages: f = f[f["age_group"].isin(ages)]
if sev: f = f[f["severity"].isin(sev)]

if f.empty:
    st.warning("No data matches these filters.")
    st.stop()

# ---- KPIs ----
k1, k2, k3, k4 = st.columns(4)
k1.metric("Symptom entries", f"{len(f):,}")
k2.metric("Drugs", f["generic_name"].nunique())
k3.metric("Cities", f["location"].nunique())
k4.metric("Severe share", f"{(f['severity'] == 'Severe').mean() * 100:.1f}%")

# ---- Row 1: by drug, by symptom ----
c1, c2 = st.columns(2)
by_drug = f["generic_name"].value_counts().reset_index()
by_drug.columns = ["drug", "entries"]
c1.plotly_chart(px.bar(by_drug, x="entries", y="drug", orientation="h",
                       title="Reports by drug").update_yaxes(autorange="reversed"))

by_sym = f["symptom"].value_counts().head(12).reset_index()
by_sym.columns = ["symptom", "entries"]
c2.plotly_chart(px.bar(by_sym, x="entries", y="symptom", orientation="h",
                       title="Top reported symptoms").update_yaxes(autorange="reversed"))

# ---- Row 2: age group, city ----
c3, c4 = st.columns(2)
by_age = f["age_group"].value_counts().reindex(
    ["0-17", "18-30", "31-45", "46-60", "60+"]).reset_index()
by_age.columns = ["age_group", "entries"]
c3.plotly_chart(px.bar(by_age, x="age_group", y="entries", title="Reports by age group"))

by_city = f["location"].value_counts().reset_index()
by_city.columns = ["city", "entries"]
c4.plotly_chart(px.bar(by_city, x="city", y="entries", title="Reports by city"))

# ---- Trend over time ----
weekly = (f.groupby([pd.Grouper(key="created_at", freq="W"), "generic_name"])
          .size().reset_index(name="entries"))
st.plotly_chart(px.line(weekly, x="created_at", y="entries", color="generic_name",
                        markers=True, title="Weekly trend by drug"))

# ---- Heatmaps ----
st.subheader("Where does each drug show up?")
h1, h2 = st.columns(2)
ct = pd.crosstab(f["generic_name"], f["location"])
h1.plotly_chart(px.imshow(ct, aspect="auto", text_auto=True,
                          title="Drug × city", color_continuous_scale="Reds"))
top_sym = f["symptom"].value_counts().head(12).index
ct2 = pd.crosstab(f["generic_name"], f[f["symptom"].isin(top_sym)]["symptom"])
h2.plotly_chart(px.imshow(ct2, aspect="auto", text_auto=True,
                          title="Drug × symptom", color_continuous_scale="Blues"))

st.caption("Data = simulated reports + reports submitted through the app.")
