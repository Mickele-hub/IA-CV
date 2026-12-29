import os
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from common import load_secrets  # noqa: E402

load_secrets()

from app.monitoring import fetch_events  # noqa: E402

st.title("📊 Monitoring")

expected = os.environ.get("ADMIN_PASSWORD", "")

if not expected:
    st.info("Définis ADMIN_PASSWORD dans les secrets pour activer cette page.")
    st.stop()

if st.text_input("Mot de passe", type="password") != expected:
    st.stop()

try:
    events = fetch_events()
except Exception as error:
    st.error(f"Lecture Supabase impossible : {type(error).__name__}")
    st.stop()

if not events:
    st.info("Aucune donnée pour le moment (ou Supabase n'est pas configuré).")
    st.stop()

data = pd.DataFrame(events)
data["created_at"] = pd.to_datetime(data["created_at"], format="ISO8601")
success = data[data["success"]]

a, b, c, d = st.columns(4)
a.metric("Analyses", len(data))
b.metric("Taux d'erreur", f"{(~data['success']).mean():.0%}")
c.metric("Durée médiane", f"{data['duration_ms'].median() / 1000:.1f} s")
d.metric("Score moyen", f"{success['match_score'].mean():.0f}" if len(success) else "-")

st.subheader("Analyses par jour")
st.bar_chart(data.groupby(data["created_at"].dt.date).size())

if len(success):
    st.subheader("Scores dans le temps (dérive du modèle)")
    st.line_chart(success.set_index("created_at")["match_score"])

st.subheader("Derniers événements")
st.dataframe(data.head(50), hide_index=True)
