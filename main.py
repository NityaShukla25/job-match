from datetime import date, datetime, timedelta

import requests
import yaml
from pymongo.errors import PyMongoError

from database import connect, load_jobs, mark_emailed, save_job
from fetch_jobs import fetch_ashby, fetch_greenhouse, fetch_lever
from filters import experience_level, is_in_india, matches_role, pay_status
from gemini import gemini_key, profile_text
from groups import is_startup
from make_page import build_page
from resume import read_resume
from scores import add_gemini_scores
from send_email import jobs_email, jobs_to_email, send_with_brevo
from skills import find_skills, score_jobs, use_gemini_scores

try:
    import fcntl
except ImportError:  # Windows has no fcntl, so there is no lock there.
    fcntl = None

FETCHERS = {
    "greenhouse": fetch_greenhouse,
    "lever": fetch_lever,
    "ashby": fetch_ashby,
}

# Hold a lock on this file until the program ends, so two updates can't overlap.
lock = open(__file__)
if fcntl:
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        raise SystemExit("Another update is still running, so this one stopped.")

with open("profile.yaml") as file:
    profile = yaml.safe_load(file)

try:
    client = connect()
    client.admin.command("ping")
except (PyMongoError, ValueError) as error:
    # Print only the kind of error: the full message can contain the server name.
    raise SystemExit(f"Could not open MongoDB ({type(error).__name__}). The last page was kept.")

jobs_collection = client["job_match"]["jobs"]
today = date.today().isoformat()

total_jobs = 0
total_matches = 0
total_new = 0

for source, fetch in FETCHERS.items():
    for board in profile["companies"][source]:
        try:
            jobs = fetch(board)
        except requests.RequestException as error:
            print("Could not fetch jobs for", board, ":", error)
            print()
            continue

        total_jobs += len(jobs)

        for job in jobs:
            if not is_in_india(job["location"]):
                continue
            if not matches_role(job["title"], profile["roles"]):
                continue

            level = experience_level(job["title"], job["description"])
            if profile["level"] == "fresher" and level == "needs experience":
                continue

            pay = pay_status(job["description"])
            if profile["hide_unpaid"] and pay == "unpaid":
                continue

            job["level"] = level
            job["pay"] = pay
            is_new = save_job(jobs_collection, job, today)

            total_matches += 1
            if is_new:
                total_new += 1
                print("*** NEW ***")
            print(job["title"])
            print(job["company"])
            print(job["location"])
            print("Experience:", level, "| Pay:", pay)
            print(job["link"])
            print()

two_days_ago = (date.today() - timedelta(days=2)).isoformat()
saved_jobs = load_jobs(jobs_collection, two_days_ago)

for job in saved_jobs:
    job["startup"] = is_startup(job["company"], profile.get("startups", []))

try:
    saved_jobs = score_jobs(saved_jobs)
    print("Scored", len(saved_jobs), "jobs against the resume")
except Exception as error:
    # The page is still useful without scores, so never stop here.
    print("Could not score the jobs:", error)

if gemini_key():
    try:
        my_skills = find_skills(read_resume())
        about_me = profile_text(my_skills, profile["roles"], profile["level"])
        add_gemini_scores(saved_jobs, client["job_match"]["scores"], about_me, today)
        saved_jobs = use_gemini_scores(saved_jobs, my_skills)
    except Exception as error:
        # Print only the kind of error: a MongoDB message can contain the server name.
        print("Gemini scoring stopped:", type(error).__name__)
else:
    print("Gemini scoring is off: no GEMINI_API_KEY in .env")

updated = datetime.now().strftime("%d %b %Y, %I:%M %p")
with open("jobs.html", "w", encoding="utf-8") as file:
    file.write(build_page(saved_jobs, today, updated, profile.get("name", "")))

to_email = jobs_to_email(saved_jobs, today)
if not profile.get("email_alerts"):
    print("Email alerts are paused")
elif to_email:
    try:
        send_with_brevo(*jobs_email(to_email))
        mark_emailed(jobs_collection, to_email, today)
        print("Emailed", len(to_email), "new jobs")
    except (ValueError, requests.RequestException) as error:
        print("Could not send the email:", error)
else:
    print("No new suitable jobs to email")

client.close()

print("Matches:", total_matches, "of", total_jobs, "jobs |", total_new, "new")
