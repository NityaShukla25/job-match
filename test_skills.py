import skills
from skills import check_skills, find_skills, skill_score, use_gemini_scores


def test_similar_names_are_not_mixed_up():
    assert find_skills("JavaScript") == {"JavaScript"}
    assert find_skills("Java") == {"Java"}
    assert find_skills("go to our office") == set()
    assert find_skills("Java, Go, and C++.") == {"Java", "Go", "C++"}


def test_different_spellings_are_one_skill():
    assert find_skills("ReactJS") == find_skills("react.js") == {"React"}


def test_score_is_out_of_100():
    job = {"Python", "SQL", "Git", "AWS", "Docker"}
    assert skill_score(job, {"Python", "SQL", "Java"}) == 40
    assert skill_score(job, job) == 100
    assert skill_score(job, {"Java"}) == 0


def test_too_few_skills_gives_no_score():
    assert skill_score({"Python", "SQL", "Git", "AWS"}, {"Python"}) is None
    assert skill_score(set(), {"Python"}) is None


def test_best_match_is_first_and_no_score_is_last(monkeypatch):
    monkeypatch.setattr(skills, "read_resume", lambda: "Python and SQL")
    jobs = skills.score_jobs([
        {"title": "No score", "description": "Python"},
        {"title": "Zero", "description": "Java, Ruby, PHP, Kotlin, Scala"},
        {"title": "Best", "description": "Python, SQL, Docker, AWS, Redis"},
    ])
    assert [job["title"] for job in jobs] == ["Best", "Zero", "No score"]
    assert [job["score"] for job in jobs] == [40, 0, None]
    assert jobs[0]["have"] == ["Python", "SQL"]
    assert jobs[0]["missing"] == ["AWS", "Docker", "Redis"]


def test_gemini_skills_are_checked_against_the_resume():
    have, missing = check_skills(
        ["Postgres", "Problem-solving", "Rust"], ["python", "React Native"], {"PostgreSQL", "Python", "React"}
    )
    assert have == ["PostgreSQL", "Python"]
    assert missing == ["React Native"]


def test_gemini_score_replaces_the_keyword_score():
    result = {"score": 85, "matched_skills": ["SQL"], "missing_skills": [], "reason": "Fits."}
    jobs = [
        {"title": "waiting", "score": 60, "have": [], "missing": [], "gemini": None},
        {"title": "scored", "score": 20, "have": [], "missing": [], "gemini": result},
    ]
    first, second = use_gemini_scores(jobs, {"SQL"})
    assert (first["title"], first["score"], first["scored_by"]) == ("scored", 85, "Gemini")
    assert second["score"] == 60 and "scored_by" not in second
