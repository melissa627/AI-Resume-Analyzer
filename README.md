# AI Resume Analyzer

Compare a resume with a job description and see which required skills match.

## Preview

![AI Resume Analyzer interface](assets/app-overview.png)

## Features

- Extracts text from uploaded PDF resumes.
- Compares resume skills with required skills in a job description.
- Shows a match score, matched skills, and missing skills.
- Displays extracted resume and job details.
- Offers an optional local demo mode that works without an API key.

## Quick start

### 1. Set up the environment

Python 3.10 or newer is required.

```bash
git clone https://github.com/melissa627/AI-Resume-Analyzer.git
cd AI-Resume-Analyzer

python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

### 2. Run the app

```bash
PYTHONPATH=src streamlit run app.py
```

Open the local URL printed by Streamlit, usually <http://localhost:8501>.

## Choose an analysis mode

### Local demo mode

Enable **Use local demo mode** in the sidebar. It needs no API key and compares a limited built in list of technologies. This mode is intended for trying the interface, it does not use AI and does not extract experience, roles, or education.

### Anthropic AI mode

Add your Anthropic API key in the sidebar, or copy `.env.example` to `.env` and replace the placeholder:

```env
ANTHROPIC_API_KEY=your-key-here
# Optional; defaults to claude-sonnet-5-5
ANTHROPIC_MODEL=claude-sonnet-5-5
```

With a key configured, AI mode is selected by default. You can still switch to demo mode in the sidebar.

> **Privacy:** AI mode sends the extracted resume text and job description to the Anthropic API. Use it only when you are comfortable sharing that information with the service. Demo mode performs its matching locally.

## Scoring and limitations

- The score is the percentage of required job skills found in the resume.
- If no required skills are detected, the score is 0%.
- Nice-to-have skills and years of experience are shown in the details but do not affect the score.
- Demo mode only recognizes its built-in list of technologies, so its results are limited.
- Scanned or image-only PDFs are not supported; OCR is not implemented.

## Project structure

```text
.
├── app.py
├── assets/
│   ├── app-overview.png
│   └── styles.css
├── src/
│   └── resume_analyzer/
│       ├── analyzer.py
│       ├── parser.py
│       ├── schemas.py
│       └── strings.py
├── .env.example
├── .gitignore
├── README.md
├── requirements.txt
└── pytest.ini
```

## Adding screenshots

Add additional screenshot files under `assets/` and embed them with Markdown:

```md
![Analysis results](assets/analysis-results.png)
```
