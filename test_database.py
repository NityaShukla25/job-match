from uuid import uuid4

import pytest

from database import connect, load_jobs, mark_emailed, save_job

JOB = {
    "link": "https://example.com/job/1",
    "title": "SDE I",
    "company": "Example",
    "location": "Pune",
    "description": "0-1 years",
    "level": "fresher",
    "pay": "not stated",
}


@pytest.fixture
def jobs():
    """An empty collection for one test, deleted afterwards. Never the real one."""
    try:
        client = connect()
    except ValueError:
        pytest.skip("MONGODB_URI is not set in .env")
    collection = client["job_match"][f"test_{uuid4().hex}"]
    yield collection
    collection.drop()
    client.close()


def test_same_job_is_saved_once(jobs):
    assert save_job(jobs, JOB, "2026-12-28") is True
    assert save_job(jobs, JOB, "2026-12-29") is False

    rows = [(job["first_seen"], job["last_seen"]) for job in jobs.find()]
    assert rows == [("2026-12-28", "2026-12-29")]


def test_same_title_with_different_link_is_kept(jobs):
    other_job = {**JOB, "link": "https://example.com/job/2"}

    assert save_job(jobs, JOB, "2026-12-28") is True
    assert save_job(jobs, other_job, "2026-12-28") is True


def test_closed_jobs_are_not_loaded(jobs):
    save_job(jobs, JOB, "2026-12-20")

    assert len(load_jobs(jobs, "2026-12-20")) == 1
    assert load_jobs(jobs, "2026-12-26") == []


def test_emailed_job_stays_emailed_when_seen_again(jobs):
    save_job(jobs, JOB, "2026-12-28")
    assert load_jobs(jobs, "2026-12-28")[0]["emailed"] is None

    mark_emailed(jobs, [JOB], "2026-12-28")
    save_job(jobs, JOB, "2026-12-29")
    assert load_jobs(jobs, "2026-12-29")[0]["emailed"] == "2026-12-28"


def test_newest_then_fresher_jobs_come_first(jobs):
    for number, level, day in [
        (1, "fresher", "2026-12-27"), (2, "not stated", "2026-12-28"), (3, "fresher", "2026-12-28"),
    ]:
        save_job(jobs, {**JOB, "link": str(number), "level": level}, day)

    assert [job["link"] for job in load_jobs(jobs, "2026-12-27")] == ["3", "2", "1"]
