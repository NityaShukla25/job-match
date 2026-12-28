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
    assert "Hevodata" in page
    assert "https://example.com/job/1" in page
    assert "1 jobs, 1 new" in page


def test_old_job_is_not_marked_new():
    page = build_page([JOB], "2026-12-29", "today")
    assert "1 jobs, 0 new" in page


def test_job_text_cannot_add_code_to_the_page():
    page = build_page([JOB], "2026-12-28", "today")
    assert "SDE &lt;I&gt;" in page
    assert "SDE <I>" not in page
