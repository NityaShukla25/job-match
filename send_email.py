import os
import smtplib
from email.message import EmailMessage

from dotenv import load_dotenv

from make_page import company_name


def send_email(subject, body):
    load_dotenv()
    address = os.getenv("EMAIL_ADDRESS")
    password = os.getenv("EMAIL_APP_PASSWORD")
    if not address or not password:
        raise ValueError("Fill in EMAIL_ADDRESS and EMAIL_APP_PASSWORD in .env first")

    message = EmailMessage()
    message["From"] = address
    message["To"] = address
    message["Subject"] = subject
    message.set_content(body)

    with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=30) as server:
        server.login(address, password)
        server.send_message(message)


def jobs_email(jobs):
    word = "job" if len(jobs) == 1 else "jobs"
    parts = []
    for job in jobs:
        parts.append(
            f"{job['title'].strip()}\n"
            f"{company_name(job['company'])} - {job['location'].strip()}\n"
            f"Experience: {job['level']}\n"
            f"{job['link']}"
        )
    return f"{len(jobs)} new {word} for you", "\n\n".join(parts)


if __name__ == "__main__":
    send_email("Job Match test", "It works! Your job emails will arrive here.")
    print("Test email sent. Check your inbox.")
