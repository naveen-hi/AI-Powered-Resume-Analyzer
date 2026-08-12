import re
from collections import Counter

DEFAULT_SKILLS = {
    "python", "java", "c++", "javascript", "typescript", "sql",
    "html", "css", "react", "node.js", "fastapi", "flask", "django",
    "machine learning", "deep learning", "nlp", "computer vision",
    "tensorflow", "pytorch", "scikit-learn", "pandas", "numpy",
    "git", "github", "docker", "aws", "azure", "gcp", "mongodb",
    "mysql", "postgresql", "rest api", "api", "rag", "llm",
    "transformers", "linux", "kubernetes", "spark", "hadoop",
    "data analysis", "data science", "power bi", "tableau"
}

SECTION_ALIASES = {
    "education": ["education", "academic background", "qualifications"],
    "experience": ["experience", "work experience", "employment"],
    "projects": ["projects", "project experience"],
    "skills": ["skills", "technical skills", "technologies"],
    "certifications": ["certifications", "certificates"],
    "summary": ["summary", "professional summary", "profile", "objective"],
}

def normalize(text):
    return re.sub(r"\s+", " ", text.lower()).strip()

def extract_skills(text, skill_set=None):
    skill_set = skill_set or DEFAULT_SKILLS
    normalized = normalize(text)
    found = []
    for skill in sorted(skill_set, key=len, reverse=True):
        pattern = r"(?<![a-z0-9+#.])" + re.escape(skill.lower()) + r"(?![a-z0-9+#.])"
        if re.search(pattern, normalized):
            found.append(skill)
    return sorted(set(found))

def keyword_tokens(text):
    words = re.findall(r"[a-zA-Z][a-zA-Z0-9+#.-]{2,}", normalize(text))
    stopwords = {
        "the", "and", "for", "with", "from", "this", "that", "are",
        "was", "were", "have", "has", "had", "you", "your", "our",
        "will", "can", "job", "role", "work", "using", "into", "their",
        "they", "who", "all", "but", "not", "its", "about", "than",
        "also", "been", "years", "year", "experience", "candidate",
        "looking", "responsibilities", "requirements", "including"
    }
    return [w for w in words if w not in stopwords]

def keyword_match(resume_text, job_text):
    resume_words = set(keyword_tokens(resume_text))
    job_counts = Counter(keyword_tokens(job_text))
    important = [word for word, _ in job_counts.most_common(50)]

    matched = [word for word in important if word in resume_words]
    missing = [word for word in important if word not in resume_words]

    score = (len(matched) / len(important) * 100) if important else 0
    return round(score, 2), matched, missing

def section_score(text):
    normalized = normalize(text)
    return {
        section: any(
            re.search(r"\b" + re.escape(alias) + r"\b", normalized)
            for alias in aliases
        )
        for section, aliases in SECTION_ALIASES.items()
    }

def ats_score(resume_text, job_text=None):
    score = 0
    details = {}

    length = len(resume_text.split())
    if 300 <= length <= 900:
        points = 20
    elif 200 <= length <= 1200:
        points = 15
    elif 100 <= length <= 1500:
        points = 10
    else:
        points = 5
    score += points
    details["length"] = points

    sections = section_score(resume_text)
    section_points = min(sum(sections.values()) * 4, 24)
    score += section_points
    details["sections"] = section_points

    skills = extract_skills(resume_text)
    skill_points = min(len(skills) * 2, 24)
    score += skill_points
    details["skills"] = skill_points

    contact_points = 0
    if re.search(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b", resume_text):
        contact_points += 3
    if re.search(r"\+?\d[\d\s().-]{8,}", resume_text):
        contact_points += 2
    score += contact_points
    details["contact"] = contact_points

    action_words = [
        "developed", "built", "implemented", "designed", "led",
        "created", "automated", "optimized", "analyzed", "deployed",
        "managed", "engineered", "improved"
    ]
    actions = sum(
        len(re.findall(r"\b" + word + r"\b", normalize(resume_text)))
        for word in action_words
    )
    action_points = min(actions * 2, 13)
    score += action_points
    details["action_verbs"] = action_points

    keyword_data = None
    if job_text:
        match_score, matched, missing = keyword_match(resume_text, job_text)
        job_points = round(match_score * 0.15)
        score = min(100, score + job_points)
        details["job_match"] = job_points
        keyword_data = {
            "match_score": match_score,
            "matched": matched,
            "missing": missing,
        }

    return min(100, score), details, skills, sections, keyword_data

def generate_suggestions(resume_text, job_text=None):
    suggestions = []
    word_count = len(resume_text.split())
    sections = section_score(resume_text)

    if word_count < 300:
        suggestions.append("Your resume is short. Add relevant projects, experience, achievements, and measurable results.")
    elif word_count > 1200:
        suggestions.append("Your resume is long. Remove repetitive or less relevant content.")

    for section, present in sections.items():
        if not present and section not in {"summary"}:
            suggestions.append(f"Add a clear {section.title()} section.")

    if not extract_skills(resume_text):
        suggestions.append("Add a dedicated Technical Skills section.")

    if not re.search(
        r"\b\d+%|\b\d+\+|\b\d+\s*(users|projects|records|customers|members|requests)\b",
        resume_text.lower(),
    ):
        suggestions.append("Add measurable achievements such as percentages, scale, speed, users, or cost savings.")

    if not re.search(
        r"\b(developed|built|implemented|designed|led|created|automated|optimized|analyzed|deployed|engineered)\b",
        resume_text.lower(),
    ):
        suggestions.append("Use strong action verbs at the beginning of achievement bullets.")

    if job_text:
        _, _, missing = keyword_match(resume_text, job_text)
        if missing:
            suggestions.append(
                "Compare the missing job keywords with the job requirements and add relevant ones only when they accurately describe your experience."
            )

    return suggestions
