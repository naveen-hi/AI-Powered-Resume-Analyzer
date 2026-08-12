# AI-Powered Resume Analyzer

A Streamlit web application that lets a user **upload a PDF resume** and receive
an ATS-style score and detailed resume analysis.

## Main feature

```text
Upload Resume PDF
       ↓
Extract PDF Text
       ↓
Analyze Resume
       ↓
┌─────────────────────────────┐
│ ATS Score                   │
│ Score Breakdown             │
│ Skills Detected             │
│ Resume Sections             │
│ Job Keyword Match           │
│ Missing Keywords            │
│ Improvement Suggestions     │
└─────────────────────────────┘
```

## Features

- PDF resume upload
- Automatic PDF text extraction
- ATS-style score from 0–100
- Score breakdown
- Technical skill detection
- Resume section detection
- Optional job description upload
- Keyword matching
- Missing keyword detection
- Resume improvement suggestions
- Local SQLite history
- Streamlit interface
- No cloud database
- No API key required

## Run the project

### 1. Create virtual environment

Windows PowerShell:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 2. Install dependencies

```powershell
pip install -r requirements.txt
```

### 3. Start the application

```powershell
streamlit run app.py
```

The browser will open the Resume Analyzer.

## How to use

1. Click **Upload Resume**.
2. Select your PDF resume.
3. Optionally upload a job description as PDF or TXT.
4. Click **Analyze Resume**.
5. View your ATS-style score and recommendations.

## Database

Analysis history is stored locally in:

```text
data/resume_analysis.db
```

The database is automatically created on the user's computer.

It is excluded from Git using `.gitignore`.

Therefore, if a professor or another user clones the project, their computer
creates its own local database. No database server or cloud account is required.

## Important PDF limitation

The analyzer works with **text-based PDFs**.

If the uploaded PDF is only a scanned image, there may be no selectable text.
OCR can be added as a future enhancement.

## ATS score

The score is an educational heuristic, not an official ATS score.

The calculation considers:

- Resume length
- Standard resume sections
- Technical skills
- Contact information
- Action verbs
- Job-description keyword overlap

The job description is optional.

## Project structure

```text
AI-Powered-Resume-Analyzer/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── resume_analyzer/
│   ├── __init__.py
│   ├── analyzer.py
│   └── database.py
│
└── data/
    └── resume_analysis.db   # created locally, not committed
```

## GitHub

```powershell
git init
git add .
git commit -m "Build PDF Resume Upload ATS Analyzer"
git branch -M main
git remote add origin YOUR_GITHUB_REPOSITORY_URL
git push -u origin main
```

Do not commit `data/resume_analysis.db`.
