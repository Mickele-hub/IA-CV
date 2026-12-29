import streamlit as st

from common import load_secrets

load_secrets()

from app.monitoring import analyze_and_log  # noqa: E402
from app.services.analyzer import (  # noqa: E402
    LOW_MATCH_THRESHOLD,
    MODERATE_MATCH_THRESHOLD,
)
from app.services.embedding_service import get_model  # noqa: E402

MAX_PDF_MB = 5

st.set_page_config(page_title="SmartCV AI", page_icon="🤖", layout="wide")


@st.cache_resource(show_spinner="Loading the AI model (first visit only)...")
def load_model():
    return get_model()


st.title("🤖 SmartCV AI")
st.write("Analyze how well your resume matches a job description.")
st.caption("Your resume is not stored. Only anonymous usage statistics are recorded.")

load_model()

left, right = st.columns(2)
cv = left.file_uploader("Resume (PDF)", type=["pdf"])
job = right.text_area("Job description", height=220)

if st.button("🚀 Analyze My Resume", type="primary"):
    if cv is None:
        st.warning("Please select a PDF resume.")
    elif cv.size > MAX_PDF_MB * 1024 * 1024:
        st.warning(f"The PDF must be smaller than {MAX_PDF_MB} MB.")
    elif not job.strip():
        st.warning("Please enter a job description.")
    else:
        try:
            with st.spinner("Analyzing..."):
                result = analyze_and_log(cv, job, source="streamlit")
        except Exception:
            st.error("The analysis failed. Check that the file is a valid PDF.")
            st.stop()

        score = result["match_score"]

        # Mêmes seuils que les recommandations du backend.
        if score >= MODERATE_MATCH_THRESHOLD:
            label = "🟢 Strong match"
        elif score >= LOW_MATCH_THRESHOLD:
            label = "🟡 Partial match"
        else:
            label = "🔴 Weak match"

        st.metric("Match score", f"{score}%")
        st.write(label)

        st.subheader("Candidate")
        for title, key in (("Name", "name"), ("Email", "email"), ("Phone", "phone")):
            st.text(f"{title}: {result['candidate'][key] or 'Not detected'}")

        matched, missing = st.columns(2)
        matched.subheader("✅ Matching skills")
        matched.write(", ".join(result["matched_skills"]) or "None detected.")
        missing.subheader("⚠️ Skills to improve")
        missing.write(", ".join(result["missing_skills"]) or "None detected.")

        st.subheader("💡 Recommendations")
        for recommendation in result["recommendations"]:
            st.write(f"- {recommendation}")
