import requests

BOARDS = ["figma", "airbnb", "gitlab"]


def fetch_jobs(board):
    url = f"https://boards-api.greenhouse.io/v1/boards/{board}/jobs"
    response = requests.get(url, timeout=10)
    data = response.json()
    return data["jobs"]


for board in BOARDS:
    jobs = fetch_jobs(board)

    for job in jobs:
        print(job["title"])
        print(job["company_name"])
        print(job["location"]["name"])
        print(job["absolute_url"])
        print()

    print("Total jobs for", board, ":", len(jobs))
    print()
