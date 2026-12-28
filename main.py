import requests

from fetch_jobs import fetch_jobs

BOARDS = ["figma", "airbnb", "gitlab"]

for board in BOARDS:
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
