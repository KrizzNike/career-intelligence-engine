"""Candidate-facing Career Intelligence Engine interface.

Run with: streamlit run src/app/streamlit_app.py
"""
from __future__ import annotations

import streamlit as st

from src.app.services import candidate_guidance, candidate_snapshot, list_candidates

st.set_page_config(page_title="Career Intelligence Engine", page_icon="🧭", layout="wide")
st.title("Career Intelligence Engine")
st.caption("Explainable readiness, market-aligned skill gaps, and a practical next-step plan.")

try:
    candidates = list_candidates()
except Exception as exc:
    st.error("The application could not connect to MySQL. Run the database and batch pipeline first.")
    st.code("python scripts/db_init.py && python scripts/load_resumes.py && python scripts/run_scoring.py")
    st.caption(f"Connection detail: {exc}")
    st.stop()

if not candidates:
    st.info("No candidates are available yet. Load the synthetic corpus, parse it, then run scoring.")
    st.stop()

labels = {f"{name} — {role.replace('_', ' ').title()}": candidate_id for candidate_id, name, role in candidates}
chosen = st.sidebar.selectbox("Candidate profile", list(labels))
snapshot = candidate_snapshot(labels[chosen])

left, right = st.columns([1, 2])
with left:
    st.metric("Career readiness", f"{snapshot.readiness:.0f}/100")
    st.caption(f"Target role: {snapshot.role.replace('_', ' ').title()}")
with right:
    st.subheader("Explainable score")
    st.bar_chart(snapshot.components, horizontal=True)

st.subheader("Skills already evidenced")
st.write(", ".join(sorted(snapshot.skills)) if snapshot.skills else "No skills have been parsed for this candidate.")

with st.spinner("Building a grounded career plan..."):
    guidance = candidate_guidance(snapshot)

st.subheader("What to do next")
st.write(guidance.summary)
for step in guidance.next_steps:
    st.checkbox(step, key=step)

if guidance.citations:
    with st.expander("Evidence used for this advice"):
        for index, citation in enumerate(guidance.citations, start=1):
            st.markdown(f"**[{index}] {citation.title} — {citation.section}**")
            st.caption(citation.text[:500])
st.caption(f"Guidance provider: {guidance.provider}. Scores and gaps are computed from the local database.")
