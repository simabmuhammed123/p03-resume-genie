"""
P03 — Resume Genie: AI-Powered Career Suite
src/engine.py — All 4 modules
"""

import os
from dotenv import load_dotenv

load_dotenv()


def get_llm():
    from langchain_groq import ChatGroq
    return ChatGroq(
        model="meta-llama/llama-4-scout-17b-16e-instruct",
        temperature=0.7,
        api_key=os.getenv("GROQ_API_KEY"),
    )


def extract_text_from_pdf(uploaded_file) -> str:
    """Extract text from uploaded PDF file."""
    try:
        import PyPDF2
        reader = PyPDF2.PdfReader(uploaded_file)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
        return text.strip()
    except Exception as e:
        return f"Error reading PDF: {e}"


def extract_text_from_docx(uploaded_file) -> str:
    """Extract text from uploaded Word file."""
    try:
        from docx import Document
        doc = Document(uploaded_file)
        text = "\n".join([para.text for para in doc.paragraphs])
        return text.strip()
    except Exception as e:
        return f"Error reading Word file: {e}"


def extract_cv_text(uploaded_file) -> str:
    """Auto-detect file type and extract text."""
    filename = uploaded_file.name.lower()
    if filename.endswith(".pdf"):
        return extract_text_from_pdf(uploaded_file)
    elif filename.endswith(".docx"):
        return extract_text_from_docx(uploaded_file)
    else:
        return uploaded_file.read().decode("utf-8", errors="ignore")


# ── MODULE 1: ATS Scorer ──────────────────────────────────────────────────────

def ats_scorer(cv_text: str, job_description: str) -> dict:
    """Score CV against job description like an ATS system."""
    try:
        llm = get_llm()
        prompt = f"""You are an expert ATS (Applicant Tracking System) and HR specialist.

Analyze this CV against the job description and provide a detailed ATS score.

CV:
{cv_text}

Job Description:
{job_description}

Provide your analysis in this EXACT format:

ATS SCORE: [number]/100

MATCHED KEYWORDS:
- [list keywords from JD found in CV]

MISSING KEYWORDS:
- [list important keywords from JD missing in CV]

STRENGTHS:
- [what the CV does well for this role]

WEAKNESSES:
- [what's holding the score down]

QUICK WINS:
- [specific things to add/change to boost the score immediately]

VERDICT: [one sentence hire/no-hire recommendation]"""

        response = llm.invoke(prompt)
        return {"result": response.content, "error": None}
    except Exception as e:
        return {"result": "", "error": str(e)}


# ── MODULE 2: Cover Letter Generator ─────────────────────────────────────────

def cover_letter_generator(cv_text: str, job_description: str, tone: str = "professional") -> dict:
    """Generate a tailored cover letter."""
    try:
        llm = get_llm()
        prompt = f"""You are an expert career coach and professional writer.

Write a compelling, tailored cover letter based on this CV and job description.

CV:
{cv_text}

Job Description:
{job_description}

Tone: {tone}

Requirements:
- 3-4 paragraphs maximum
- Opening: hook that grabs attention, mention the role
- Body: match 2-3 specific experiences from CV to JD requirements
- Closing: confident call to action
- Do NOT use generic phrases like "I am writing to apply"
- Use specific numbers and achievements from the CV
- Sound human, not AI-generated
- Keep under 350 words

Write the complete cover letter now:"""

        response = llm.invoke(prompt)
        return {"result": response.content, "error": None}
    except Exception as e:
        return {"result": "", "error": str(e)}


# ── MODULE 3: Career Coach Chatbot ───────────────────────────────────────────

def career_coach(cv_text: str, user_question: str, chat_history: list = []) -> dict:
    """AI career coach that has read your CV."""
    try:
        llm = get_llm()

        history_text = ""
        if chat_history:
            history_text = "\n".join([
                f"{'User' if msg['role'] == 'user' else 'Coach'}: {msg['content']}"
                for msg in chat_history[-6:]
            ])

        prompt = f"""You are an expert career coach specializing in the GCC job market 
(Saudi Arabia, UAE, Qatar, Kuwait, Bahrain, Oman) and EPC/oil & gas industry.

You have carefully read this candidate's CV:
{cv_text}

Previous conversation:
{history_text}

The candidate asks: {user_question}

Provide specific, actionable advice based on their actual CV content.
Be direct and practical. Reference specific items from their CV.
Keep response under 200 words unless a detailed answer is needed."""

        response = llm.invoke(prompt)
        return {"result": response.content, "error": None}
    except Exception as e:
        return {"result": "", "error": str(e)}


# ── MODULE 4: Gap Analyzer ────────────────────────────────────────────────────

def gap_analyzer(cv_text: str, job_description: str) -> dict:
    """Analyze skill gaps between CV and job description."""
    try:
        llm = get_llm()
        prompt = f"""You are a senior HR consultant and career strategist.

Compare this CV against the job description and identify all gaps.

CV:
{cv_text}

Job Description:
{job_description}

Provide analysis in this EXACT format:

CRITICAL GAPS (must fix before applying):
- [gap]: [how to address it]

NICE-TO-HAVE GAPS (would strengthen application):
- [gap]: [how to address it]

CV IMPROVEMENTS NEEDED:
- [specific section/line to improve]

CERTIFICATIONS TO ADD:
- [relevant certifications for this role]

EXPERIENCE TO HIGHLIGHT MORE:
- [existing experience that should be emphasized differently]

ACTION PLAN (30-60-90 days):
- Week 1-2: [immediate actions]
- Month 1: [short term]
- Month 2-3: [medium term]"""

        response = llm.invoke(prompt)
        return {"result": response.content, "error": None}
    except Exception as e:
        return {"result": "", "error": str(e)}


# ── MODULE 5: CV Improver ─────────────────────────────────────────────────────

def cv_improver(cv_text: str) -> dict:
    """General CV improvement suggestions."""
    try:
        llm = get_llm()
        prompt = f"""You are an expert CV writer with 15 years experience in technical recruitment.

Review this CV and provide specific improvement suggestions:

CV:
{cv_text}

Provide feedback in this format:

OVERALL RATING: [X/10]

FORMATTING ISSUES:
- [specific issues]

WEAK BULLET POINTS (rewrite these):
[original] → [improved version with metrics]

MISSING SECTIONS:
- [what should be added]

POWER WORDS TO ADD:
- [industry-specific power words]

SUMMARY SECTION (write an improved professional summary):
[write a compelling 3-line professional summary based on their experience]"""

        response = llm.invoke(prompt)
        return {"result": response.content, "error": None}
    except Exception as e:
        return {"result": "", "error": str(e)}
