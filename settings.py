"""Get keys, settings and skills, on this computer or on a server."""
import os
from pathlib import Path

import yaml
from dotenv import load_dotenv

FOLDER = Path(__file__).parent
SHARED = ("roles", "level", "hide_unpaid", "email_alerts", "companies", "startups")


def get_key(name):
    """A key from the environment, or from .env when that file is there."""
    load_dotenv(FOLDER / ".env")
    return os.getenv(name) or ""


def read_local_settings(folder=FOLDER):
    """Settings from profile.yaml, and skill names from resume.pdf if it is there."""
    from resume import read_resume
    from skills import find_skills

    settings = yaml.safe_load((folder / "profile.yaml").read_text(encoding="utf-8"))
    resume = folder / "resume.pdf"
    settings["skills"] = sorted(find_skills(read_resume(resume))) if resume.exists() else []
    return settings


def server_copy(settings):
    """Only what a server needs. The name and the resume text are left out."""
    return {name: settings[name] for name in (*SHARED, "skills") if name in settings}


def load_settings(collection, folder=FOLDER):
    """Use the local files if they are here, and the copy in MongoDB if not."""
    if (folder / "profile.yaml").exists():
        return read_local_settings(folder)
    saved = collection.find_one({"_id": "settings"})
    if not saved:
        raise ValueError("No settings found. Run upload_settings.py on your computer first.")
    return saved
