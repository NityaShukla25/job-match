import requests

from clean_text import clean_text


def fetch_jobs(board):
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
