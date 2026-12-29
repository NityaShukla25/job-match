import re

from resume import read_resume

SKILLS = {
    "Python": r"python", "Java": r"java", "JavaScript": r"javascript|js|es6",
    "TypeScript": r"typescript", "C++": r"c\+\+", "C#": r"c#|\.net",
    "Go": r"golang|(?-i:Go)(?=\s*[,/)]|\s+(?:and|or)\s)", "Rust": r"rust", "Ruby": r"ruby|rails",
    "PHP": r"php", "Kotlin": r"kotlin", "Scala": r"scala", "SQL": r"sql",
    "HTML": r"html5?", "CSS": r"css3?|tailwind|bootstrap", "React": r"react(?:\.?js)?",
    "Angular": r"angular(?:js)?", "Vue": r"vue(?:\.?js)?", "Next.js": r"next\.?js",
    "Node.js": r"node(?:\.?js)?", "Express": r"express\.?js|(?-i:Express)", "Django": r"django",
    "Flask": r"flask", "FastAPI": r"fastapi", "Spring": r"spring(?: ?boot)?",
    "REST APIs": r"rest(?:ful)? ?apis?|(?-i:REST)|restful", "GraphQL": r"graphql",
    "Microservices": r"micro-?services?", "MySQL": r"mysql", "PostgreSQL": r"postgres(?:ql)?",
    "MongoDB": r"mongo(?:db)?", "Redis": r"redis", "Kafka": r"kafka",
    "Docker": r"docker|containers?", "Kubernetes": r"kubernetes|k8s", "AWS": r"aws|amazon web services",
    "Azure": r"azure", "Google Cloud": r"gcp|google cloud", "Terraform": r"terraform",
    "CI/CD": r"ci ?/ ?cd|jenkins|github actions", "Git": r"git|github", "Linux": r"linux|unix",
    "Machine learning": r"machine learning|ml", "Deep learning": r"deep learning|neural networks?",
    "LLMs": r"llms?|large language models?|gen(?:erative)? ?ai|gpt", "RAG": r"rag|retrieval.augmented",
    "NLP": r"nlp|natural language processing", "PyTorch": r"pytorch", "TensorFlow": r"tensorflow|keras",
    "scikit-learn": r"scikit-learn|sklearn", "Pandas": r"pandas", "NumPy": r"numpy",
    "Data structures": r"data structures?|algorithms?|dsa", "OOP": r"oops?|object.oriented",
    "System design": r"system design|distributed systems?", "Testing": r"unit tests?|unit testing|selenium|pytest|junit|test automation",
}
# With fewer skills than this, a score would say very little.
MIN_SKILLS = 5

PATTERNS = {
    name: re.compile(rf"(?<![\w.]){'(?:' + pattern + ')'}(?![\w+#])", re.IGNORECASE)
    for name, pattern in SKILLS.items()
}


def find_skills(text):
    return {name for name, pattern in PATTERNS.items() if pattern.search(text)}


def skill_score(job_skills, my_skills):
    """Share of the job's skills found in the resume, from 0 to 100."""
    if len(job_skills) < MIN_SKILLS:
        return None
    return round(100 * len(job_skills & my_skills) / len(job_skills))


def best_first(jobs):
    return sorted(
        jobs,
        key=lambda job: -1 if job.get("score") is None else job["score"],
        reverse=True,
    )


def score_jobs(jobs):
    """Compare each job's skills to the resume. Best match first, no score last."""
    my_skills = find_skills(read_resume())
    scored = []
    for job in jobs:
        job_skills = find_skills(f"{job['title']}. {job['description']}")
        scored.append({
            **job,
            "score": skill_score(job_skills, my_skills),
            "have": sorted(job_skills & my_skills),
            "missing": sorted(job_skills - my_skills),
        })
    return best_first(scored)


def check_skills(matched, missing, my_skills):
    """Correct Gemini's two lists using the skills really found in the resume."""
    # "Postgres" becomes "PostgreSQL". A match that isn't in the resume is dropped.
    have = {name for skill in matched for name in find_skills(skill) & my_skills}
    mine = {name.lower(): name for name in my_skills}
    have |= {mine[skill.lower()] for skill in missing if skill.lower() in mine}
    return sorted(have), [skill for skill in missing if skill.lower() not in mine]


def use_gemini_scores(jobs, my_skills):
    """Show the Gemini score where there is one, and keep the keyword score elsewhere."""
    for job in jobs:
        result = job.get("gemini")
        if result:
            job["have"], job["missing"] = check_skills(
                result["matched_skills"], result["missing_skills"], my_skills
            )
            job["score"] = result["score"]
            job["reason"] = result["reason"]
            job["scored_by"] = "Gemini"
    return best_first(jobs)
