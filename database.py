"""Store jobs in MongoDB. The job link is the _id, so a job can't repeat."""
from pathlib import Path

from dotenv import dotenv_values
from pymongo import MongoClient

LEVEL_ORDER = {"fresher": 1, "about 1 year": 2}


def connect():
    address = dotenv_values(Path(__file__).with_name(".env")).get("MONGODB_URI") or ""
    if not address.startswith(("mongodb://", "mongodb+srv://")):
        raise ValueError("MONGODB_URI in .env is not a MongoDB connection string")
    return MongoClient(address, serverSelectionTimeoutMS=15000)


def save_job(jobs, job, today):
    """Add the job, or update it if it is already saved. Returns True if new."""
    changing = ("title", "location", "description", "level", "pay")
    result = jobs.update_one(
        {"_id": job["link"]},
        {
            "$set": {**{name: job[name] for name in changing}, "last_seen": today},
            "$setOnInsert": {
                "company": job["company"], "first_seen": today, "emailed": None,
            },
        },
        upsert=True,
    )
    return result.upserted_id is not None


def load_jobs(jobs, since):
    """Jobs seen since that day: newest first, then freshers first, then by title."""
    found = [
        {"link": job.pop("_id"), **job}
        for job in jobs.find({"last_seen": {"$gte": since}})
    ]
    found.sort(key=lambda job: (LEVEL_ORDER.get(job["level"], 3), job["title"]))
    found.sort(key=lambda job: job["first_seen"], reverse=True)
    return found


def mark_emailed(jobs, sent, today):
    links = [job["link"] for job in sent]
    jobs.update_many({"_id": {"$in": links}}, {"$set": {"emailed": today}})
