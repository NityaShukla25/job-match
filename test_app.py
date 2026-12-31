from datetime import date

import pytest
from fastapi.testclient import TestClient
from pymongo.errors import ServerSelectionTimeoutError

import app
import login

PASSWORD = "made-up-password"

JOB = {
    "_id": "https://example.com/1", "title": "Backend Engineer", "company": "acme",
    "location": "Pune, India", "description": "Python, SQL, Docker, React and Java", "level": "fresher",
    "pay": "not stated", "first_seen": "2026-12-31", "last_seen": "2026-12-31", "emailed": None,
}
SCORE = {
    "_id": JOB["_id"], "score": 81, "matched_skills": ["Python"],
    "missing_skills": ["SQL"], "reason": "A made-up reason.",
}


class FakeCollection:
    def __init__(self, *saved):
        self.saved = saved

    def find_one(self, query):
        return self.saved[0] if self.saved else None

    def find(self, query):
        return [dict(item) for item in self.saved]


def fake_database(scores=()):
    return {
        "settings": FakeCollection({"_id": "settings", "skills": ["Python"]}),
        "jobs": FakeCollection(JOB),
        "scores": FakeCollection(*scores),
    }


def test_page_shows_the_saved_gemini_score():
    page = app.dashboard_page(fake_database([SCORE]), date(2026, 12, 31))
    assert "Backend Engineer" in page
    assert "<b>81<small>" in page
    assert "Updated 31 Dec 2026" in page


def test_page_uses_keywords_when_there_is_no_saved_score():
    page = app.dashboard_page(fake_database(), date(2026, 12, 31))
    assert "Keywords</p>" in page


class FakeGuesses:
    def __init__(self):
        self.counts = {}

    def update_one(self, query, change, upsert):
        self.counts[query["_id"]] = self.counts.get(query["_id"], 0) + 1

    def find_one(self, query):
        return {"count": self.counts[query["_id"]]}

    def delete_many(self, query):
        self.counts.clear()


@pytest.fixture
def site(monkeypatch):
    database = {**fake_database([SCORE]), "login_guesses": FakeGuesses()}
    monkeypatch.setattr(app, "get_database", lambda: database)
    monkeypatch.setenv("DASHBOARD_PASSWORD", PASSWORD)
    monkeypatch.setattr(login.time, "time", lambda: 1_800_000_000)
    return TestClient(app.app, base_url="https://jobs.example.com")


def test_jobs_are_hidden_without_the_password(site):
    page = site.get("/").text
    assert "Backend Engineer" not in page
    assert 'type="password"' in page


def test_right_password_shows_the_jobs_until_sign_out(site):
    reply = site.post("/login", data={"password": PASSWORD}, follow_redirects=False)
    cookie = reply.headers["set-cookie"].lower()
    assert "httponly" in cookie and "secure" in cookie and "samesite=lax" in cookie
    assert PASSWORD not in cookie
    assert "Backend Engineer" in site.get("/").text
    assert "Backend Engineer" not in site.post("/logout").text


def test_wrong_password_is_refused(site):
    assert site.post("/login", data={"password": "wrong"}).status_code == 401
    assert site.post("/login", data={"password": "pässword"}).status_code == 401
    assert site.post("/login").status_code == 401
    assert "Backend Engineer" not in site.get("/").text


def test_too_many_guesses_block_even_the_right_password(site):
    for _ in range(login.MAX_GUESSES):
        assert site.post("/login", data={"password": "wrong"}).status_code == 401
    assert site.post("/login", data={"password": PASSWORD}).status_code == 429


def test_changed_or_old_cookies_are_refused():
    now = 1_800_000_000
    cookie = login.make_cookie(PASSWORD, now)
    signature = cookie.partition(".")[2]
    assert login.is_signed_in(cookie, PASSWORD, now)
    assert not login.is_signed_in(cookie, "another-password", now)
    assert not login.is_signed_in(cookie, PASSWORD, now + login.STAY_SIGNED_IN + 1)
    assert not login.is_signed_in(f"{now * 2}.{signature}", PASSWORD, now)
    for bad in (None, "", "abc", "123", "123.é"):
        assert not login.is_signed_in(bad, PASSWORD, now)


@pytest.mark.parametrize("password", ["", "short"])
def test_site_stays_closed_without_a_good_password(site, monkeypatch, password):
    monkeypatch.setenv("DASHBOARD_PASSWORD", password)
    assert site.get("/").status_code == 503
    assert site.post("/login", data={"password": password}).status_code == 503


def test_database_error_hides_the_details(site, monkeypatch, capsys):
    def fail():
        raise ServerSelectionTimeoutError("secret-server.example.net")

    monkeypatch.setattr(app, "get_database", fail)
    reply = site.post("/login", data={"password": PASSWORD})
    assert reply.status_code == 503
    assert "secret-server" not in reply.text + capsys.readouterr().out


def test_every_reply_has_the_safety_headers(site):
    reply = site.get("/")
    assert reply.headers["cache-control"] == "no-store"
    assert reply.headers["x-frame-options"] == "DENY"
