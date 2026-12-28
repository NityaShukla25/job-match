from datetime import date, datetime, timedelta

import requests
import yaml

from database import load_jobs, open_database, save_job
from fetch_jobs import fetch_ashby, fetch_greenhouse, fetch_lever
from filters import experience_level, is_in_india, matches_role, pay_status
from make_page import build_page

FETCHERS = {
    "greenhouse": fetch_greenhouse,
    "lever": fetch_lever,
    "ashby": fetch_ashby,
}

with open("profile.yaml") as file:
    profile = yaml.safe_load(file)

connection = open_database("jobs.db")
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
            is_new = save_job(connection, job, today)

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
saved_jobs = load_jobs(connection, two_days_ago)
connection.close()

updated = datetime.now().strftime("%d %b %Y, %I:%M %p")
with open("jobs.html", "w", encoding="utf-8") as file:
    file.write(build_page(saved_jobs, today, updated))

print("Matches:", total_matches, "of", total_jobs, "jobs |", total_new, "new")
