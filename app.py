import io
from pathlib import Path

import fitz  # PyMuPDF
import streamlit as st

from resume_analyzer.analyzer import ats_score, generate_suggestions
from resume_analyzer.database import initialize_database, save_analysis

initialize_database()

st.set_page_config(
    page_title="AI-Powered Resume Analyzer",
    page_icon="📄",
    layout="wide",
)

st.title("📄 AI-Powered Resume Analyzer")
st.markdown(
    "Upload your **PDF resume** and optionally a **job description** to get "
    "an ATS-style score, detected skills, keyword matching, and improvement suggestions."
)

def extract_pdf_text(uploaded_file):
    data = uploaded_file.read()
    if not data:
        raise ValueError("The uploaded PDF is empty.")

    doc = fitz.open(stream=data, filetype="pdf")
    pages = [page.get_text("text") for page in doc]
    doc.close()

    text = "\n".join(pages).strip()
    if not text:
        raise ValueError(
            "No selectable text was found in this PDF. "
            "If the resume is scanned/image-only, OCR is required."
        )
    return text

def extract_job_text(uploaded_file):
    if uploaded_file is None:
        return None
    if uploaded_file.name.lower().endswith(".pdf"):
        return extract_pdf_text(uploaded_file)
    return uploaded_file.read().decode("utf-8", errors="ignore").strip()

resume_file = st.file_uploader(
    "Upload Resume",
    type=["pdf"],
    help="Upload a text-based PDF resume.",
)

job_file = st.file_uploader(
    "Upload Job Description (optional)",
    type=["pdf", "txt"],
)

if resume_file:
    st.success(f"Resume uploaded: {resume_file.name}")

    if st.button("🚀 Analyze Resume", type="primary", use_container_width=True):
        with st.spinner("Extracting and analyzing your resume..."):
            try:
                resume_text = extract_pdf_text(resume_file)
                job_text = extract_job_text(job_file)

                score, details, skills, sections, keyword_data = ats_score(
                    resume_text, job_text
                )
                suggestions = generate_suggestions(resume_text, job_text)

                save_analysis(
                    resume_file.name,
                    score,
                    keyword_data["match_score"] if keyword_data else None,
                    skills,
                    suggestions,
                )

                st.session_state["analysis"] = {
                    "score": score,
                    "details": details,
                    "skills": skills,
                    "sections": sections,
                    "keyword_data": keyword_data,
                    "suggestions": suggestions,
                    "word_count": len(resume_text.split()),
                }
            except Exception as exc:
                st.error(str(exc))

result = st.session_state.get("analysis")

if result:
    st.divider()
    st.subheader("📊 ATS Analysis Result")

    score = result["score"]
    if score >= 80:
        label = "Excellent"
    elif score >= 65:
        label = "Good"
    elif score >= 50:
        label = "Needs Improvement"
    else:
        label = "Needs Major Improvement"

    c1, c2, c3 = st.columns(3)
    c1.metric("ATS Score", f"{score}/100")
    c2.metric("Resume Words", result["word_count"])
    c3.metric("Overall Assessment", label)

    st.progress(score / 100)

    st.subheader("🧠 Score Breakdown")
    details = result["details"]
    breakdown = {
        "Resume Length": details.get("length", 0),
        "Resume Sections": details.get("sections", 0),
        "Technical Skills": details.get("skills", 0),
        "Contact Information": details.get("contact", 0),
        "Action Verbs": details.get("action_verbs", 0),
    }
    if result["keyword_data"]:
        breakdown["Job Keyword Match"] = details.get("job_match", 0)

    for name, points in breakdown.items():
        st.write(f"**{name}:** {points} points")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("🛠️ Detected Skills")
        if result["skills"]:
            st.write(", ".join(result["skills"]))
        else:
            st.warning("No supported technical skills were detected.")

    with col2:
        st.subheader("📑 Resume Sections")
        for section, present in result["sections"].items():
            st.write(("✅ " if present else "❌ ") + section.title())

    if result["keyword_data"]:
        st.subheader("🎯 Job Description Match")
        kd = result["keyword_data"]
        st.metric("Keyword Match", f"{kd['match_score']}%")

        col3, col4 = st.columns(2)
        with col3:
            st.write("**Matched Keywords**")
            st.write(", ".join(kd["matched"]) or "None")
        with col4:
            st.write("**Potentially Missing Keywords**")
            st.write(", ".join(kd["missing"]) or "None")

    st.subheader("💡 Improvement Suggestions")
    if result["suggestions"]:
        for suggestion in result["suggestions"]:
            st.warning(suggestion)
    else:
        st.success("No major issues were detected by the analyzer.")

    with st.expander("🔍 Extracted Resume Text"):
        st.text_area(
            "Resume text used for analysis",
            value=extract_pdf_text(resume_file),
            height=300,
        )

st.divider()
st.caption(
    "Educational ATS-style analyzer. The score is a transparent heuristic, "
    "not an official ATS score or a guarantee of hiring results. "
    "Your uploaded resume is processed locally by this application."
)
