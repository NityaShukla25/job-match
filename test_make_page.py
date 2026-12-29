from make_page import build_page

JOB = {
    "title": "SDE <I>",
    "company": "hevodata",
    "location": "Pune",
    "link": "https://example.com/job/1",
    "level": "fresher",
    "first_seen": "2026-12-28",
}


def test_page_shows_the_job():
    page = build_page([JOB], "2026-12-28", "today")
    assert "Hevo Data" in page
    assert "https://example.com/job/1" in page
    assert "1 job, 1 new" in page


def test_old_job_is_not_marked_new():
    page = build_page([JOB], "2026-12-29", "today")
    assert "1 job, 0 new" in page


def test_job_text_cannot_add_code_to_the_page():
    page = build_page([JOB], "2026-12-28", "today")
    assert "SDE &lt;I&gt;" in page
    assert "SDE <I>" not in page


def test_score_and_skills_are_shown():
    assert "/100" not in build_page([JOB], "2026-12-28", "today")
    job = {**JOB, "score": 40, "have": ["Python", "SQL"], "missing": ["AWS", "Docker", "Go"]}
    page = build_page([job], "2026-12-28", "today")
    assert "40<small>/100</small></b>Keywords" in page
    assert "<b>Matched</b><ul><li>Python</li><li>SQL</li></ul>" in page
    assert "<b>Missing</b><ul><li>AWS</li><li>Docker</li><li>Go</li></ul>" in page
    assert page.count('<i class="on"></i>') == 2


def test_gemini_score_shows_its_reason():
    job = {**JOB, "score": 85, "have": [], "missing": [], "scored_by": "Gemini", "reason": "Fits <b>"}
    page = build_page([job], "2026-12-28", "today")
    assert "85<small>/100</small></b>Gemini" in page
    assert '<p class="reason">Fits &lt;b&gt;</p>' in page


def test_score_of_zero_is_still_a_score():
    job = {**JOB, "score": 0, "have": [], "missing": ["AWS"]}
    assert "0<small>/100" in build_page([job], "2026-12-28", "today")


def test_job_without_a_score_says_so():
    job = {**JOB, "score": None, "have": ["Python"], "missing": []}
    page = build_page([job], "2026-12-28", "today")
    assert "Not enough information" in page
    assert "/100" not in page


def test_page_has_the_name():
    page = build_page([JOB], "2026-12-28", "today", "A <b>")
    assert 'data-name="A &lt;b&gt;"' in page
