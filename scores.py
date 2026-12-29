"""Save each job's Gemini score in MongoDB, once per job."""
from pymongo.errors import DuplicateKeyError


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
