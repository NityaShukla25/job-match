"""Run one update. It prints only counts, because a server's log can be public."""
from datetime import date, datetime, timedelta

import requests
from pymongo.errors import PyMongoError

from database import connect, load_jobs, mark_emailed, save_job
from fetch_jobs import fetch_ashby, fetch_greenhouse, fetch_lever
from filters import experience_level, is_in_india, matches_role, pay_status
from gemini import gemini_key, profile_text
from groups import is_startup
from make_page import build_page
from scores import add_gemini_scores
from send_email import jobs_email, jobs_to_email, send_with_brevo
from settings import load_settings
from skills import score_jobs, use_gemini_scores

try:
    import fcntl
except ImportError:  # Windows has no fcntl, so there is no lock there.
    fcntl = None

FETCHERS = {
    "greenhouse": fetch_greenhouse,
    "lever": fetch_lever,
    "ashby": fetch_ashby,
}


def get_lock():
    """Hold a lock on this file until the program ends, so two updates can't overlap."""
    lock = open(__file__)
    if fcntl:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise SystemExit("Another update is still running, so this one stopped.")
    return lock


def suits_me(job, settings):
    """Add the job's level and pay, and check it against the settings."""
    if not is_in_india(job["location"]) or not matches_role(job["title"], settings["roles"]):
        return False
    job["level"] = experience_level(job["title"], job["description"])
    job["pay"] = pay_status(job["description"])
    if settings["level"] == "fresher" and job["level"] == "needs experience":
        return False
    return not (settings["hide_unpaid"] and job["pay"] == "unpaid")


def collect_jobs(collection, settings, today):
    total = matches = new = skipped = 0
    for source, fetch in FETCHERS.items():
        for board in settings["companies"].get(source) or []:
            try:
                jobs = fetch(board)
            except requests.RequestException:
                skipped += 1
                continue
            total += len(jobs)
            for job in jobs:
                if suits_me(job, settings):
                    matches += 1
                    new += save_job(collection, job, today)
    print("Matches:", matches, "of", total, "jobs |", new, "new |", skipped, "job boards skipped")


def score_all(jobs, scores, settings, today):
    skills = set(settings["skills"])
    if not skills:
        print("Scoring is off: no skills found")
        return jobs
    jobs = score_jobs(jobs, skills)
    if not gemini_key():
        print("Gemini scoring is off: no GEMINI_API_KEY")
        return jobs
    try:
        about_me = profile_text(skills, settings["roles"], settings["level"])
        add_gemini_scores(jobs, scores, about_me, today)
        return use_gemini_scores(jobs, skills)
    except Exception as error:
        # The page is still useful with keyword scores, so never stop here.
        print("Gemini scoring stopped:", type(error).__name__)
        return jobs


def email_jobs(jobs, collection, settings, today):
    if not settings.get("email_alerts"):
        print("Email alerts are paused")
        return
    to_email = jobs_to_email(jobs, today)
    if not to_email:
        print("No new suitable jobs to email")
        return
    try:
        send_with_brevo(*jobs_email(to_email))
    except (ValueError, requests.RequestException) as error:
        print("Could not send the email:", error)
        return
    mark_emailed(collection, to_email, today)
    print("Emailed", len(to_email), "new jobs")


def main():
    today = date.today().isoformat()
    with connect() as client:
        client.admin.command("ping")
        database = client["job_match"]
        settings = load_settings(database["settings"])
        collect_jobs(database["jobs"], settings, today)

        two_days_ago = (date.today() - timedelta(days=2)).isoformat()
        jobs = load_jobs(database["jobs"], two_days_ago)
        for job in jobs:
            job["startup"] = is_startup(job["company"], settings.get("startups") or [])
        jobs = score_all(jobs, database["scores"], settings, today)

        updated = datetime.now().strftime("%d %b %Y, %I:%M %p")
        page = build_page(jobs, today, updated, settings.get("name", ""))
        with open("jobs.html", "w", encoding="utf-8") as file:
            file.write(page)

        email_jobs(jobs, database["jobs"], settings, today)


if __name__ == "__main__":
    lock = get_lock()
    try:
        main()
    except PyMongoError as error:
        # Print only the kind of error: the full message can contain the server name.
        raise SystemExit(f"MongoDB stopped the update ({type(error).__name__}).") from None
    except ValueError as error:
        raise SystemExit(f"The update stopped: {error}") from None
