import requests
import yaml

from fetch_jobs import fetch_ashby, fetch_greenhouse, fetch_lever
from filters import is_in_india, matches_role

FETCHERS = {
    "greenhouse": fetch_greenhouse,
    "lever": fetch_lever,
    "ashby": fetch_ashby,
}

with open("profile.yaml") as file:
    profile = yaml.safe_load(file)

for source, fetch in FETCHERS.items():
    for board in profile["companies"][source]:
        try:
            jobs = fetch(board)
        except requests.RequestException as error:
            print("Could not fetch jobs for", board, ":", error)
            print()
            continue

        matches = []
        for job in jobs:
            if is_in_india(job["location"]) and matches_role(job["title"], profile["roles"]):
                matches.append(job)

        for job in matches:
            print(job["title"])
            print(job["company"])
            print(job["location"])
            print(job["link"])
            print()

        print("Matches for", board, ":", len(matches), "of", len(jobs))
        print()
