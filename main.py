import requests
import yaml

from fetch_jobs import fetch_jobs

with open("profile.yaml") as file:
    profile = yaml.safe_load(file)

for board in profile["companies"]["greenhouse"]:
    try:
        jobs = fetch_jobs(board)
    except requests.RequestException as error:
        print("Could not fetch jobs for", board, ":", error)
        print()
        continue

    for job in jobs:
        print(job["title"])
        print(job["company_name"])
        print(job["location"]["name"])
        print(job["absolute_url"])
        print()

    print("Total jobs for", board, ":", len(jobs))
    print()
