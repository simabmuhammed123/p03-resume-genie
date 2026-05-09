"""
P03 — Resume Genie: AI-Powered Career Suite
app.py — Streamlit UI
Run: streamlit run app.py
"""

import streamlit as st
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))
from engine import (
    extract_cv_text, ats_scorer, cover_letter_generator,
    career_coach, gap_analyzer, cv_improver
)

# ── Page Config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Resume Genie",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .stApp { background-color: #f0f4f1; color: #1a2e1f; }
    .main-title {
        font-size: 2.8rem;
        font-weight: 800;
        background: linear-gradient(135deg, #58a6ff, #bc8cff);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0;
    }
    .subtitle { color: #4a6741; font-size: 1rem; margin-top: 0; }
    .score-box {
        background: #ffffff;
        border: 1px solid #c8dac8;
        border-radius: 10px;
        padding: 20px;
        text-align: center;
        margin: 10px 0;
    }
    .score-number {
        font-size: 4rem;
        font-weight: 900;
        line-height: 1;
    }
    .result-box {
        background: #ffffff;
        border: 1px solid #c8dac8;
        border-radius: 8px;
        padding: 20px;
        font-size: 0.9rem;
        line-height: 1.7;
        white-space: pre-wrap;
        font-family: 'Georgia', serif;
    }
    .module-card {
        background: #ffffff;
        border: 1px solid #c8dac8;
        border-radius: 10px;
        padding: 16px;
        margin: 8px 0;
        cursor: pointer;
    }
    .module-card:hover { border-color: #58a6ff; }
    .tip { background: #ffffff; border-left: 3px solid #58a6ff;
           padding: 10px 14px; border-radius: 0 6px 6px 0;
           font-size: 0.82rem; color: #4a6741; margin: 8px 0; }
    .chat-user { background: #e8f0e9; border-radius: 8px;
                 padding: 10px 14px; margin: 6px 0; font-size: 0.9rem; }
    .chat-coach { background: #ffffff; border: 1px solid #c8dac8;
                  border-radius: 8px; padding: 10px 14px;
                  margin: 6px 0; font-size: 0.9rem; }
</style>
""", unsafe_allow_html=True)

# ── Session State ─────────────────────────────────────────────────────────────
if "cv_text" not in st.session_state:
    st.session_state.cv_text = ""
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "active_module" not in st.session_state:
    st.session_state.active_module = "ATS Scorer"

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 💼 Resume Genie")
    st.markdown("---")

    st.markdown("### 📄 Upload Your CV")
    uploaded_file = st.file_uploader(
        "Drop your CV here",
        type=["pdf", "docx", "txt"],
        label_visibility="collapsed"
    )

    if uploaded_file:
        with st.spinner("Reading CV..."):
            cv_text = extract_cv_text(uploaded_file)
            if cv_text and not cv_text.startswith("Error"):
                st.session_state.cv_text = cv_text
                st.success(f"✅ CV loaded — {len(cv_text.split())} words")
            else:
                st.error(cv_text)

    if st.session_state.cv_text:
        with st.expander("Preview CV text"):
            st.text(st.session_state.cv_text[:800] + "...")

    st.markdown("---")
    st.markdown("### 🧭 Select Module")
    modules = ["ATS Scorer", "Cover Letter", "Career Coach", "Gap Analyzer", "CV Improver"]
    for mod in modules:
        icons = {"ATS Scorer": "📊", "Cover Letter": "✉️",
                 "Career Coach": "🎯", "Gap Analyzer": "🔍", "CV Improver": "⚡"}
        if st.button(f"{icons[mod]}  {mod}", use_container_width=True,
                     type="primary" if st.session_state.active_module == mod else "secondary"):
            st.session_state.active_module = mod
            st.rerun()

    st.markdown("---")
    st.markdown(
        "<div class='tip'>💡 Upload your CV first, then select any module. "
        "All modules use your uploaded CV as context.</div>",
        unsafe_allow_html=True
    )

# ── Main Header ───────────────────────────────────────────────────────────────
st.markdown('<h1 class="main-title">💼 Resume Genie</h1>', unsafe_allow_html=True)
st.markdown('<p class="subtitle">AI-Powered Career Suite — ATS Score · Cover Letter · Career Coach · Gap Analysis</p>',
            unsafe_allow_html=True)
st.markdown("---")

# ── CV Check ─────────────────────────────────────────────────────────────────
if not st.session_state.cv_text:
    st.info("👈 Upload your CV in the sidebar to get started.")
    st.markdown("### What Resume Genie does:")
    cols = st.columns(4)
    features = [
        ("📊", "ATS Scorer", "Score your CV vs any job description 0-100"),
        ("✉️", "Cover Letter", "Generate tailored cover letters instantly"),
        ("🎯", "Career Coach", "Chat with an AI that has read your CV"),
        ("🔍", "Gap Analyzer", "Find missing skills and how to fix them"),
    ]
    for col, (icon, title, desc) in zip(cols, features):
        with col:
            st.markdown(f"""
            <div class='module-card'>
                <div style='font-size:2rem'>{icon}</div>
                <div style='font-weight:700;margin:8px 0 4px'>{title}</div>
                <div style='color:#8b949e;font-size:0.82rem'>{desc}</div>
            </div>""", unsafe_allow_html=True)
    st.stop()

# ── MODULE: ATS Scorer ────────────────────────────────────────────────────────
if st.session_state.active_module == "ATS Scorer":
    st.markdown("## 📊 ATS Scorer")
    st.markdown("Paste a job description to see how well your CV matches.")

    jd = st.text_area("Job Description", height=200,
                       placeholder="Paste the full job description here...")

    if st.button("🔍 Analyse ATS Score", type="primary", use_container_width=True):
        if not jd.strip():
            st.warning("Please paste a job description first.")
        else:
            with st.spinner("Analysing your CV against the job description..."):
                result = ats_scorer(st.session_state.cv_text, jd)

            if result["error"]:
                st.error(f"Error: {result['error']}")
            else:
                text = result["result"]

                # Extract score
                score = 0
                for line in text.split("\n"):
                    if "ATS SCORE:" in line:
                        try:
                            score = int(''.join(filter(str.isdigit, line.split(":")[1].split("/")[0])))
                        except:
                            pass

                # Score display
                color = "#4CAF50" if score >= 70 else "#FF9800" if score >= 50 else "#F44336"
                verdict = "Strong Match" if score >= 70 else "Needs Work" if score >= 50 else "Weak Match"

                col1, col2, col3 = st.columns([1, 1, 1])
                with col1:
                    st.markdown(f"""<div class='score-box'>
                        <div class='score-number' style='color:{color}'>{score}</div>
                        <div style='color:#8b949e;font-size:0.8rem'>out of 100</div>
                    </div>""", unsafe_allow_html=True)
                with col2:
                    st.markdown(f"""<div class='score-box'>
                        <div style='font-size:1.8rem;font-weight:800;color:{color}'>{verdict}</div>
                        <div style='color:#8b949e;font-size:0.8rem'>ATS Verdict</div>
                    </div>""", unsafe_allow_html=True)
                with col3:
                    apply = "Yes — Apply Now" if score >= 70 else "Improve First" if score >= 50 else "Not Ready Yet"
                    st.markdown(f"""<div class='score-box'>
                        <div style='font-size:1.4rem;font-weight:800;color:{color}'>{apply}</div>
                        <div style='color:#8b949e;font-size:0.8rem'>Recommendation</div>
                    </div>""", unsafe_allow_html=True)

                st.markdown("### 📋 Full Analysis")
                st.markdown(f"<div class='result-box'>{text}</div>",
                            unsafe_allow_html=True)

                st.download_button("⬇️ Download Analysis",
                                   data=text,
                                   file_name="ats_analysis.txt",
                                   mime="text/plain")

# ── MODULE: Cover Letter ──────────────────────────────────────────────────────
elif st.session_state.active_module == "Cover Letter":
    st.markdown("## ✉️ Cover Letter Generator")
    st.markdown("Generate a tailored cover letter based on your CV and the job description.")

    jd = st.text_area("Job Description", height=180,
                       placeholder="Paste the job description here...")
    tone = st.selectbox("Tone", ["Professional", "Confident", "Enthusiastic", "Concise"])

    if st.button("✍️ Generate Cover Letter", type="primary", use_container_width=True):
        if not jd.strip():
            st.warning("Please paste a job description first.")
        else:
            with st.spinner("Writing your cover letter..."):
                result = cover_letter_generator(
                    st.session_state.cv_text, jd, tone.lower()
                )

            if result["error"]:
                st.error(f"Error: {result['error']}")
            else:
                st.markdown("### ✉️ Your Cover Letter")
                st.markdown(f"<div class='result-box'>{result['result']}</div>",
                            unsafe_allow_html=True)

                col1, col2 = st.columns(2)
                with col1:
                    st.download_button("⬇️ Download .txt",
                                       data=result["result"],
                                       file_name="cover_letter.txt",
                                       mime="text/plain",
                                       use_container_width=True)
                with col2:
                    word_count = len(result["result"].split())
                    st.metric("Word Count", word_count)

# ── MODULE: Career Coach ──────────────────────────────────────────────────────
elif st.session_state.active_module == "Career Coach":
    st.markdown("## 🎯 AI Career Coach")
    st.markdown("Chat with an AI that has read your CV. Ask anything about your career.")

    # Quick question buttons
    st.markdown("**Quick questions:**")
    qcols = st.columns(3)
    quick_qs = [
        "What roles am I best suited for in the GCC?",
        "How should I position my PMP certification?",
        "What's my strongest selling point?",
        "How do I transition to a senior role?",
        "What salary should I target in UAE?",
        "How can I stand out from other applicants?",
    ]
    for i, q in enumerate(quick_qs):
        with qcols[i % 3]:
            if st.button(q, key=f"q_{i}", use_container_width=True):
                with st.spinner("Coach is thinking..."):
                    result = career_coach(
                        st.session_state.cv_text, q,
                        st.session_state.chat_history
                    )
                if not result["error"]:
                    st.session_state.chat_history.append({"role": "user", "content": q})
                    st.session_state.chat_history.append({"role": "coach", "content": result["result"]})
                    st.rerun()

    st.markdown("---")

    # Chat history
    for msg in st.session_state.chat_history:
        if msg["role"] == "user":
            st.markdown(f"<div class='chat-user'>👤 <b>You:</b> {msg['content']}</div>",
                        unsafe_allow_html=True)
        else:
            st.markdown(f"<div class='chat-coach'>🎯 <b>Coach:</b> {msg['content']}</div>",
                        unsafe_allow_html=True)

    # Custom question
    user_q = st.text_input("Ask your career coach anything...",
                            placeholder="e.g. Should I apply for this role or wait?")

    col1, col2 = st.columns([4, 1])
    with col1:
        ask = st.button("💬 Ask Coach", type="primary", use_container_width=True)
    with col2:
        if st.button("🗑️ Clear", use_container_width=True):
            st.session_state.chat_history = []
            st.rerun()

    if ask and user_q.strip():
        with st.spinner("Coach is thinking..."):
            result = career_coach(
                st.session_state.cv_text, user_q,
                st.session_state.chat_history
            )
        if result["error"]:
            st.error(f"Error: {result['error']}")
        else:
            st.session_state.chat_history.append({"role": "user", "content": user_q})
            st.session_state.chat_history.append({"role": "coach", "content": result["result"]})
            st.rerun()

# ── MODULE: Gap Analyzer ──────────────────────────────────────────────────────
elif st.session_state.active_module == "Gap Analyzer":
    st.markdown("## 🔍 Skill Gap Analyzer")
    st.markdown("Find exactly what's missing from your CV for a specific role.")

    jd = st.text_area("Job Description", height=200,
                       placeholder="Paste the job description here...")

    if st.button("🔍 Analyse Gaps", type="primary", use_container_width=True):
        if not jd.strip():
            st.warning("Please paste a job description first.")
        else:
            with st.spinner("Analysing skill gaps..."):
                result = gap_analyzer(st.session_state.cv_text, jd)

            if result["error"]:
                st.error(f"Error: {result['error']}")
            else:
                st.markdown("### 🔍 Gap Analysis Report")
                st.markdown(f"<div class='result-box'>{result['result']}</div>",
                            unsafe_allow_html=True)

                st.download_button("⬇️ Download Gap Report",
                                   data=result["result"],
                                   file_name="gap_analysis.txt",
                                   mime="text/plain")

# ── MODULE: CV Improver ───────────────────────────────────────────────────────
elif st.session_state.active_module == "CV Improver":
    st.markdown("## ⚡ CV Improver")
    st.markdown("Get specific improvement suggestions for your CV — no job description needed.")

    if st.button("⚡ Improve My CV", type="primary", use_container_width=True):
        with st.spinner("Reviewing your CV..."):
            result = cv_improver(st.session_state.cv_text)

        if result["error"]:
            st.error(f"Error: {result['error']}")
        else:
            st.markdown("### ⚡ CV Improvement Report")
            st.markdown(f"<div class='result-box'>{result['result']}</div>",
                        unsafe_allow_html=True)

            st.download_button("⬇️ Download Improvement Report",
                               data=result["result"],
                               file_name="cv_improvements.txt",
                               mime="text/plain")
