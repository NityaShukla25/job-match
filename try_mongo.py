"""Save, read and delete one made-up score in MongoDB. Never prints the address."""
import re
from datetime import date

from pymongo.errors import PyMongoError

from database import connect
from scores import find_score, save_score

LINK = "https://example.com/jobs/made-up-job"
RESULT = {
    "score": 60,
    "similarity": 0.91,
    "matched_skills": ["Python", "REST APIs"],
    "missing_skills": ["Django", "PostgreSQL", "Docker"],
    "reason": "Made-up result for testing.",
    "model": "gemini-3.5-flash-lite",
    "scored_on": date.today().isoformat(),
}


def hide_address(message):
    message = re.sub(r"mongodb(\+srv)?://\S+", "<address hidden>", message)
    return re.sub(r"[\w.-]+\.mongodb\.net\S*", "<server hidden>", message)


def test_run(scores):
    print("1. Saved:", save_score(scores, LINK, RESULT))
    try:
        print("2. Read back the same:", find_score(scores, LINK) == {**RESULT, "_id": LINK})
        print("3. Saved a second time:", save_score(scores, LINK, {**RESULT, "score": 99}))
        print("4. Score is still:", find_score(scores, LINK)["score"])
    finally:
        print("5. Deleted:", scores.delete_one({"_id": LINK}).deleted_count)
    print("6. Found after deleting:", find_score(scores, LINK))
    print("Documents left:", scores.count_documents({}))


if __name__ == "__main__":
    try:
        with connect() as client:
            test_run(client["job_match"]["scores"])
    except (PyMongoError, ValueError) as error:
        raise SystemExit(f"{type(error).__name__}: {hide_address(str(error))[:600]}")
