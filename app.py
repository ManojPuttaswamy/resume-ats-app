import os
import json
import streamlit as st
from dotenv import load_dotenv
import io
import PyPDF2
import docx


from src.parsing import extract_bullets
from src.prompts import build_prompt
from src.ai_client import call_llm_json
from src.schemas import validate_result_schema,normalize_result_schema
from src.diffing import diff_html

# --------------------------------------------------
# Setup
# --------------------------------------------------
load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")

st.set_page_config(
    page_title="ATS Resume Tailor & Keyword Map",
    layout="wide"
)

st.title("ATS Resume Tailor + Keyword Map")
st.caption("Upload resume and paste job description. Get ATS score, keyword gaps, and rewritten bullets")

# --------------------------------------------------
# Sidebar controls
# --------------------------------------------------
with st.sidebar:
    st.header("Controls")

    target_role = st.selectbox("Target Role", ["SWE", "Data", "PM", "DevOps", "Security"])
    seniority = st.selectbox("Seniority", ["New Grad", "Mid", "Senior"])
    tone = st.selectbox("Tone", ["Bold", "Balanced", "Conservative"])

    strict_ats = st.toggle("Strict ATS Mode", True)
    demo_mode = st.toggle("Demo Mode", False)

    temperature = st.slider("Creativity", 0.0, 1.0, 0.4, 0.1)
    max_bullets = st.slider("Bullets to rewrite", 5, 20, 10)

# --------------------------------------------------
# Inputs
# --------------------------------------------------
resume_file = st.file_uploader("Upload Resume (PDF, DOCX, or TXT)",
    type=["pdf", "docx", "txt"])
job_desc = st.text_area("Paste Job Description", height=220)

analyze = st.button("Analyze Resume", type="primary")


# --------------------------------------------------
# Helpers
# --------------------------------------------------
def render_scores(scores: dict):
    st.subheader("Scores")

    cols = st.columns(4)

    for idx, key in enumerate(["ats_fit", "clarity", "impact", "formatting"]):
        val = int(scores.get(key, 0))
        with cols[idx]:
            st.metric(key.replace("_", " ").title(), f"{val}/100")
            st.progress(val)


def render_keywords(km: dict):
    st.subheader("ATS Keyword Map")

    c1, c2, c3 = st.columns(3)

    with c1:
        st.markdown("### Matched")
        st.write(km.get("matched", []))

    with c2:
        st.markdown("### Missing")
        st.write(km.get("missing", []))

    with c3:
        st.markdown("### Low Confidence")
        st.write(km.get("low_confidence", []))


def render_top_fixes(fixes):
    st.subheader("Top Fixes")

    if not isinstance(fixes, list):
        st.warning("Top fixes output was not in the expected format.")
        st.write(fixes)
        return

    for i, f in enumerate(fixes, 1):
        if not isinstance(f, dict):
            f = {"title": "Fix", "why_it_matters": str(f), "how_to_fix": ""}

        title = f.get("title", "Fix")
        with st.expander(f"{i}. {title}", expanded=(i == 1)):
            st.write("**Why:**", f.get("why_it_matters", ""))
            st.write("**How:**", f.get("how_to_fix", ""))



def render_bullet_rewrites(items):
    st.subheader("Bullet Rewrites")

    for idx, item in enumerate(items, 1):
        original = item["original"]

        with st.expander(f"{idx}. {original[:80]}..."):
            st.markdown("**Original**")
            st.write(original)

            for r in item["rewrites"]:
                st.markdown(f"### {r['version_name']}")
                st.write(r["rewrite"])

                st.markdown("**Before → After (diff)**", unsafe_allow_html=True)
                st.markdown(diff_html(original, r["rewrite"]), unsafe_allow_html=True)

                c1, c2 = st.columns(2)
                with c1:
                    st.write("Suggested Metrics:", r["suggested_metrics"])
                with c2:
                    st.write("Keywords Added:", r["keywords_added"])

                st.divider()

def extract_text_from_file(uploaded_file):
    file_type = uploaded_file.type

    # TXT
    if file_type == "text/plain":
        return uploaded_file.read().decode("utf-8")

    # PDF
    elif file_type == "application/pdf":
        pdf_reader = PyPDF2.PdfReader(io.BytesIO(uploaded_file.read()))
        text = []
        for page in pdf_reader.pages:
            text.append(page.extract_text() or "")
        return "\n".join(text)

    # DOCX
    elif file_type in [
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    ]:
        doc = docx.Document(io.BytesIO(uploaded_file.read()))
        return "\n".join([p.text for p in doc.paragraphs])

    else:
        raise ValueError("Unsupported file type")
                


# --------------------------------------------------
# Main Logic
# --------------------------------------------------
if analyze:

    if not resume_file:
        st.error("Please upload resume")
        st.stop()

    if not job_desc.strip():
        st.error("Please paste job description")
        st.stop()

    resume_text = extract_text_from_file(resume_file)


    bullets = extract_bullets(resume_text, limit=max_bullets)

    # -------------------------
    # DEMO MODE (no API needed)
    # -------------------------
    if demo_mode:
        with open("tests/sample_output.json") as f:
            result = json.load(f)

    # -------------------------
    # Real AI mode
    # -------------------------
    else:
        if not OPENAI_API_KEY:
            st.error("OPENAI_API_KEY missing. Enable Demo Mode or set your key.")
            st.stop()

        prompt = build_prompt(
            resume_text,
            job_desc,
            bullets,
            target_role,
            seniority,
            tone,
            strict_ats
        )

        with st.spinner("Calling AI..."):
            result = call_llm_json(
                prompt,
                api_key=OPENAI_API_KEY,
                temperature=temperature
            )
            
    # st.subheader("Debug: Raw model output (parsed)")
    # st.json(result)
    # st.stop()
      

    # Validate schema
    result=normalize_result_schema(result);
    validate_result_schema(result)

    # --------------------------------------------------
    # Render output
    # --------------------------------------------------
    render_scores(result["scores"])
    render_keywords(result["keyword_map"])
    render_top_fixes(result["top_fixes"])
    render_bullet_rewrites(result["bullet_rewrites"])

    st.divider()

    st.subheader("Tailored Guidance")
    ts = result["ats_tailored_summary"]

    st.write("**Headline:**", ts["headline"])
    st.write("**Core Skills:**", ts["core_skills_to_emphasize"])
    st.write("**Move Up:**", ts["projects_or_experience_to_move_up"])
    st.write("**Sections to Add/Adjust:**", ts["sections_to_add_or_adjust"])

    with st.expander("Raw JSON"):
        st.json(result)
