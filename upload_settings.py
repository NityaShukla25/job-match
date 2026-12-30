"""Copy your settings and skill names to MongoDB, so a server can use them.

Run this again whenever you change profile.yaml or resume.pdf.
"""
from pymongo.errors import PyMongoError

from database import connect
from settings import read_local_settings, server_copy

if __name__ == "__main__":
    copy = server_copy(read_local_settings())
    if not copy["skills"]:
        raise SystemExit("No skills found in resume.pdf, so nothing was copied.")
    try:
        with connect() as client:
            client["job_match"]["settings"].replace_one({"_id": "settings"}, copy, upsert=True)
    except (PyMongoError, ValueError) as error:
        raise SystemExit(f"Could not save the settings ({type(error).__name__}).")
    boards = sum(len(names) for names in copy["companies"].values())
    print("Copied", len(copy["skills"]), "skills,", len(copy["roles"]), "roles and", boards, "companies")
    print("Not copied: your name and resume")
