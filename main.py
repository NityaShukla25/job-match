import requests
import yaml

from fetch_jobs import fetch_ashby, fetch_greenhouse, fetch_lever
from filters import experience_level, is_in_india, matches_role, pay_status

FETCHERS = {
    "greenhouse": fetch_greenhouse,
    "lever": fetch_lever,
    "ashby": fetch_ashby,
}

with open("profile.yaml") as file:
    profile = yaml.safe_load(file)

total_jobs = 0
total_matches = 0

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

            total_matches += 1
            print(job["title"])
            print(job["company"])
            print(job["location"])
            print("Experience:", level, "| Pay:", pay)
            print(job["link"])
            print()

print("Matches:", total_matches, "of", total_jobs, "jobs")
