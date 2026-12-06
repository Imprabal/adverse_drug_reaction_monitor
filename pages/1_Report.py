import streamlit as st
from utils.db import init_db, add_report
from utils.mapping import brand_list, to_generic
from utils.openfda import known_side_effects

init_db()
st.title("📝 Report a Side Effect")

COMMON_SYMPTOMS = ["nausea", "headache", "dizziness", "rash", "vomiting",
                   "diarrhoea", "fatigue", "abdominal pain", "pruritus",
                   "palpitations", "insomnia", "dry mouth"]

with st.form("report_form"):
    brand = st.selectbox("Medicine name", brand_list())
    dose = st.text_input("Dose (e.g. 500 mg twice daily)")
    c1, c2, c3 = st.columns(3)
    age = c1.number_input("Age", 1, 110, 30)
    gender = c2.selectbox("Gender", ["Male", "Female", "Other"])
    location = c3.selectbox("City", ["Lucknow", "Delhi", "Mumbai", "Kolkata",
                                     "Chennai", "Bengaluru", "Patna", "Jaipur"])
    symptoms = st.multiselect("Symptoms", COMMON_SYMPTOMS)
    other = st.text_input("Other symptom (optional)")
    severity = st.select_slider("Severity", ["Mild", "Moderate", "Severe"])
    submitted = st.form_submit_button("Submit report")

if submitted:
    all_symptoms = symptoms + ([other] if other.strip() else [])
    if not all_symptoms:
        st.error("Please select or enter at least one symptom.")
    else:
        generic, us_name = to_generic(brand)
        add_report(brand, generic, dose, age, gender, location,
                   all_symptoms, severity)
        st.success(f"Report saved. {brand} maps to generic: **{generic}**")

        if severity == "Severe":
            st.error("Severe reaction: please contact a doctor or visit the "
                     "nearest hospital now.")

        known = dict(known_side_effects(us_name))
        if not known:
            st.warning("No public reference data found for this drug.")
        else:
            for s in all_symptoms:
                if s.lower() in known:
                    st.write(f"✅ **{s}**: known side effect "
                             f"({known[s.lower()]} reports in openFDA)")
                else:
                    st.write(f"⚠️ **{s}**: not in known list, possible new signal")
