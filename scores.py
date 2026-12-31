"""Score each job with Gemini once, and save the result in MongoDB."""
import time

from pymongo.errors import DuplicateKeyError

from gemini import GeminiError, score_with_gemini

RETRY_AFTER = 20  # seconds to wait before asking again about the same job
PAUSE = 4  # seconds between jobs, to stay under the free per-minute limit
MAX_FAILURES = 3  # failed jobs in a row before giving up until the next run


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


def ask_gemini(profile, job):
    """Ask once, and once more after a short wait if it fails."""
    try:
        return score_with_gemini(profile, job)
    except GeminiError:
        time.sleep(RETRY_AFTER)
        return score_with_gemini(profile, job)


def add_saved_scores(jobs, scores):
    """Put the saved Gemini result in job["gemini"], or None if there isn't one."""
    links = [job["link"] for job in jobs]
    saved = {score["_id"]: score for score in scores.find({"_id": {"$in": links}})}
    for job in jobs:
        job["gemini"] = saved.get(job["link"])


def add_gemini_scores(jobs, scores, profile, today):
    """Add the saved scores, then ask Gemini about the jobs that have none."""
    add_saved_scores(jobs, scores)
    waiting = [job for job in jobs if job["gemini"] is None]
    new = failures = 0
    for job in waiting:
        try:
            result = {**ask_gemini(profile, job), "scored_on": today}
        except GeminiError as error:
            print("Gemini could not score a job:", str(error).split(":")[0])
            failures += 1
            if failures == MAX_FAILURES:
                print("Gemini failed", MAX_FAILURES, "times in a row, so it can wait for the next run")
                break
            continue
        failures = 0
        save_score(scores, job["link"], result)
        job["gemini"] = result
        new += 1
        time.sleep(PAUSE)

    print("Gemini scores:", len(jobs) - len(waiting), "already saved,", new, "new,", len(waiting) - new, "still waiting")
