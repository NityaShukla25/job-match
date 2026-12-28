from database import open_database, save_job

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
