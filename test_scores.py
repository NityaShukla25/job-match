import pytest

import scores
from gemini import GeminiError

RESULT = {"score": 60, "reason": "Fits."}


class FakeScores:
    """Stands in for the MongoDB collection, so these tests need no internet."""

    def __init__(self, *saved):
        self.saved = {score["_id"]: score for score in saved}

    def find(self, query):
        return [self.saved[link] for link in query["_id"]["$in"] if link in self.saved]

    def insert_one(self, score):
        self.saved[score["_id"]] = score


@pytest.fixture
def gemini(monkeypatch):
    """Record each call. A link in `failing` fails that many times."""
    calls, failing = [], {}

    def fake(profile, job):
        calls.append(job["link"])
        if failing.get(job["link"], 0) > 0:
            failing[job["link"]] -= 1
            raise GeminiError("busy")
        return dict(RESULT)

    monkeypatch.setattr(scores, "score_with_gemini", fake)
    monkeypatch.setattr(scores.time, "sleep", lambda seconds: None)
    return calls, failing


def make_jobs(*links):
    return [{"link": link, "title": link} for link in links]


def test_saved_job_is_not_asked_again(gemini):
    calls, _ = gemini
    saved = FakeScores({"_id": "a", "score": 10})
    jobs = make_jobs("a", "b")
    scores.add_gemini_scores(jobs, saved, "me", "2026-12-29")

    assert calls == ["b"]
    assert [job["gemini"]["score"] for job in jobs] == [10, 60]
    assert saved.saved["b"] == {**RESULT, "_id": "b", "scored_on": "2026-12-29"}


def test_busy_gemini_is_asked_once_more(gemini):
    calls, failing = gemini
    failing["a"] = 1
    jobs = make_jobs("a")
    scores.add_gemini_scores(jobs, FakeScores(), "me", "2026-12-29")

    assert calls == ["a", "a"]
    assert jobs[0]["gemini"]["score"] == 60


def test_failed_job_is_not_saved(gemini):
    _, failing = gemini
    failing["a"] = 2
    saved = FakeScores()
    jobs = make_jobs("a", "b")
    scores.add_gemini_scores(jobs, saved, "me", "2026-12-29")

    assert jobs[0]["gemini"] is None
    assert list(saved.saved) == ["b"]


def test_stops_after_three_failed_jobs_in_a_row(gemini):
    calls, failing = gemini
    failing.update(a=2, b=2, c=2)
    jobs = make_jobs("a", "b", "c", "d")
    scores.add_gemini_scores(jobs, FakeScores(), "me", "2026-12-29")

    assert calls == ["a", "a", "b", "b", "c", "c"]
    assert jobs[3]["gemini"] is None
