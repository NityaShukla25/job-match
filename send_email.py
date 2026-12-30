import re
from html import escape

import requests

from make_page import company_name
from settings import get_key

BREVO = "https://api.brevo.com/v3/smtp/email"
GOOD_SCORE = 70


def send_with_brevo(subject, body):
    """Send yourself an email through Brevo. Raises ValueError if it is refused."""
    address = get_key("EMAIL_ADDRESS")
    key = get_key("BREVO_API_KEY")
    if not address or not key:
        raise ValueError("EMAIL_ADDRESS or BREVO_API_KEY is missing")

    reply = requests.post(
        BREVO,
        headers={"api-key": key},
        json={
            "sender": {"name": "JobRadar", "email": address},
            "to": [{"email": address}],
            "subject": subject,
            "htmlContent": "<p>" + escape(body).replace("\n", "<br>") + "</p>",
        },
        timeout=30,
    )
    if reply.status_code != 201:
        # Brevo's message can repeat the address, the key or this computer's IP address.
        message = reply.text[:400].replace(address, "<address>").replace(key, "<key>")
        message = re.sub(r"\b\d{1,3}(\.\d{1,3}){3}\b|\b(?:[0-9a-f]{0,4}:){3,}[0-9a-f]{0,4}", "<ip>", message)
        raise ValueError(f"Brevo refused the email: {reply.status_code} {message}")


def jobs_to_email(jobs, today):
    """Open jobs that fit well and have not been emailed yet."""
    chosen = []
    for job in jobs:
        if job["emailed"] is not None or job["last_seen"] != today:
            continue
        # Give Gemini until the next day to score a new job, then use keywords.
        if not job.get("gemini") and job["first_seen"] == today:
            continue
        if (job.get("score") or 0) >= GOOD_SCORE:
            chosen.append(job)
    return chosen


def jobs_email(jobs):
    word = "job" if len(jobs) == 1 else "jobs"
    parts = []
    for job in jobs:
        parts.append(
            f"{job['title'].strip()}\n"
            f"{company_name(job['company'])} - {job['location'].strip()}\n"
            f"Score: {job['score']}/100 ({job.get('scored_by', 'Keywords')})\n"
            f"Experience: {job['level']}\n"
            + (f"{job['reason']}\n" if job.get("reason") else "") +
            f"{job['link']}"
        )
    return f"{len(jobs)} new {word} for you", "\n\n".join(parts)


if __name__ == "__main__":
    try:
        send_with_brevo("JobRadar test", "It works! Your job emails will arrive here.")
    except (ValueError, requests.RequestException) as error:
        raise SystemExit(f"Could not send the email: {error}")
    print("Test email sent. Check your inbox.")
