import streamlit as st
from utils.db import init_db

st.set_page_config(page_title="ADR Monitor", page_icon="💊", layout="wide")
init_db()

st.title("💊 Adverse Drug Reaction Monitor")
st.write("Report medicine side effects, detect unusual patterns across reports, "
         "and compare them against known drug data.")

c1, c2, c3 = st.columns(3)
c1.info("**📝 Report**\n\nSubmit a side effect. Brand names map to generics automatically.")
c2.info("**📊 Dashboard**\n\nTrends by drug, age group, city and time.")
c3.info("**🚨 Signals**\n\nPRR flags unusual patterns and checks them against openFDA.")

st.caption("Informational tool only. Not a substitute for medical advice. "
           "In an emergency, contact a doctor or call 112. Demo data is simulated.")
