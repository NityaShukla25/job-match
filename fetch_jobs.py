import requests

from clean_text import clean_text


def fetch_greenhouse(board):
    url = f"https://boards-api.greenhouse.io/v1/boards/{board}/jobs?content=true"
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    data = response.json()

    jobs = []
    for item in data["jobs"]:
        job = {
            "title": item["title"],
            "company": item["company_name"],
            "location": item["location"]["name"],
            "link": item["absolute_url"],
            "description": clean_text(item["content"]),
        }
        jobs.append(job)
    return jobs


def fetch_lever(board):
    url = f"https://api.lever.co/v0/postings/{board}?mode=json"
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    data = response.json()

    jobs = []
    for item in data:
        parts = [item["description"]]
        for section in item["lists"]:
            parts.append(section["text"])
            parts.append(section["content"])
        parts.append(item["additional"])

        job = {
            "title": item["text"],
            "company": board,
            "location": "; ".join(item["categories"]["allLocations"]),
            "link": item["hostedUrl"],
            "description": clean_text(" ".join(parts)),
        }
        jobs.append(job)
    return jobs


def fetch_ashby(board):
    url = f"https://api.ashbyhq.com/posting-api/job-board/{board}"
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    data = response.json()

    jobs = []
    for item in data["jobs"]:
        locations = [item["location"]]
        for extra in item["secondaryLocations"]:
            locations.append(extra["location"])

        job = {
            "title": item["title"],
            "company": board,
            "location": "; ".join(locations),
            "link": item["jobUrl"],
            "description": clean_text(item["descriptionHtml"]),
        }
        jobs.append(job)
    return jobs
