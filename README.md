# P03 — Resume Genie: AI-Powered Career Suite

Upload your CV and get instant AI-powered career tools — ATS scoring, cover letters, career coaching, and skill gap analysis.

## Modules

| Module | What it does |
|--------|-------------|
| ATS Scorer | Score your CV vs job description 0-100 |
| Cover Letter | Generate tailored cover letters |
| Career Coach | Chat with AI that has read your CV |
| Gap Analyzer | Find missing skills + 90-day action plan |
| CV Improver | General CV improvement suggestions |

## Setup

```bash
# 1. Install
pip install -r requirements.txt

# 2. Set API key
cp .env.example .env
# Edit .env and add your GROQ_API_KEY

# 3. Run
streamlit run app.py
```

## Stack
- LLM: Groq — llama-4-scout-17b-16e-instruct
- UI: Streamlit
- PDF Parser: PyPDF2
- Word Parser: python-docx
