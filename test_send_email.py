import pytest

import send_email

from send_email import jobs_email

JOB = {
    "title": "SDE I",
    "company": "hevodata",
    "location": "Pune",
    "level": "fresher",
    "link": "https://example.com/job/1",
}


def test_email_lists_the_jobs():
    subject, body = jobs_email([JOB])
    assert subject == "1 new job for you"
    assert "SDE I" in body
    assert "Hevo Data - Pune" in body
    assert "https://example.com/job/1" in body


def test_subject_counts_several_jobs():
    subject, _ = jobs_email([JOB, JOB])
    assert subject == "2 new jobs for you"


class Reply:
    def __init__(self, status_code, text=""):
        self.status_code = status_code
        self.text = text


def use_brevo(monkeypatch, reply):
    sent = {}
    monkeypatch.setattr(send_email, "load_dotenv", lambda: None)
    monkeypatch.setenv("EMAIL_ADDRESS", "me@example.com")
    monkeypatch.setenv("BREVO_API_KEY", "secret-key")
    monkeypatch.setattr(send_email.requests, "post", lambda url, **details: sent.update(details) or reply)
    return sent


def test_brevo_email_goes_only_to_me(monkeypatch):
    sent = use_brevo(monkeypatch, Reply(201))
    send_email.send_with_brevo("Hi", "A <b>\nB")
    assert sent["json"]["to"] == [{"email": "me@example.com"}]
    assert sent["json"]["htmlContent"] == "<p>A &lt;b&gt;<br>B</p>"


def test_brevo_error_hides_private_details(monkeypatch):
    use_brevo(monkeypatch, Reply(401, "me@example.com secret-key from 10.1.2.3 or 2401:db8:1::9 not allowed"))
    with pytest.raises(ValueError) as error:
        send_email.send_with_brevo("Hi", "Hello")
    assert str(error.value) == (
        "Brevo refused the email: 401 <address> <key> from <ip> or <ip> not allowed"
    )
