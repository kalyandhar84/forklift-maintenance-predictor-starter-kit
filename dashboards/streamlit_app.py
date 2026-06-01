from __future__ import annotations

import sys
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Forklift Maintenance Predictor", layout="wide")
st.title("Forklift Maintenance Predictor")
st.caption("Local starter dashboard for explainable forklift maintenance risk")

path = sys.argv[1] if len(sys.argv) > 1 else "data/predictions.csv"
df = pd.read_csv(path)

col1, col2, col3, col4 = st.columns(4)
col1.metric("Rows", len(df))
col2.metric("Assets", df["equipment_id"].nunique() if "equipment_id" in df else 0)
col3.metric("Average risk", round(float(df["risk_score"].mean()), 3) if "risk_score" in df else 0)
col4.metric("High risk rows", int((df["risk_score"] >= 0.68).sum()) if "risk_score" in df else 0)

st.subheader("Risk level distribution")
st.bar_chart(df["risk_level"].value_counts())

st.subheader("Subsystem distribution")
st.bar_chart(df["primary_subsystem"].value_counts())

st.subheader("Highest risk assets")
st.dataframe(df.sort_values("risk_score", ascending=False).head(50), use_container_width=True)
