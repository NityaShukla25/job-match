from database import load_jobs, mark_emailed, open_database, save_job

JOB = {
    "link": "https://example.com/job/1",
    "title": "SDE I",
    "company": "Example",
    "location": "Pune",
    "description": "0-1 years",
    "level": "fresher",
    "pay": "not stated",
}


def test_same_job_is_saved_once():
    connection = open_database(":memory:")

    assert save_job(connection, JOB, "2026-12-28") is True
    assert save_job(connection, JOB, "2026-12-29") is False

    rows = connection.execute("SELECT first_seen, last_seen FROM jobs").fetchall()
    assert rows == [("2026-12-28", "2026-12-29")]


def test_same_title_with_different_link_is_kept():
    connection = open_database(":memory:")
    other_job = {**JOB, "link": "https://example.com/job/2"}

    assert save_job(connection, JOB, "2026-12-28") is True
    assert save_job(connection, other_job, "2026-12-28") is True


def test_closed_jobs_are_not_loaded():
    connection = open_database(":memory:")
    save_job(connection, JOB, "2026-12-20")

    assert len(load_jobs(connection, "2026-12-20")) == 1
    assert load_jobs(connection, "2026-12-26") == []


def test_emailed_job_stays_emailed_when_seen_again():
    connection = open_database(":memory:")
    save_job(connection, JOB, "2026-12-28")
    assert load_jobs(connection, "2026-12-28")[0]["emailed"] is None

    mark_emailed(connection, [JOB], "2026-12-28")
    save_job(connection, JOB, "2026-12-29")
    assert load_jobs(connection, "2026-12-29")[0]["emailed"] == "2026-12-28"
