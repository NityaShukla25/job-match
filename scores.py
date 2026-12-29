"""Save each job's Gemini score in MongoDB, once per job."""
from pathlib import Path

from dotenv import dotenv_values
from pymongo import MongoClient
from pymongo.errors import DuplicateKeyError


def connect():
    address = dotenv_values(Path(__file__).with_name(".env")).get("MONGODB_URI") or ""
    if not address.startswith(("mongodb://", "mongodb+srv://")):
        raise ValueError("MONGODB_URI in .env is not a MongoDB connection string")
    return MongoClient(address, serverSelectionTimeoutMS=15000)


def find_score(scores, link):
    """The saved score for this job, or None if it has not been scored."""
    return scores.find_one({"_id": link})


def save_score(scores, link, result):
    """Save a new score. Returns False, changing nothing, if the job has one."""
    try:
        scores.insert_one({**result, "_id": link})
    except DuplicateKeyError:
        return False
    return True
