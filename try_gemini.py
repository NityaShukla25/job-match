"""Score three saved jobs with Gemini and compare with the keyword scores.

Add --details to also see the matched and missing skills and the reasons.
"""
import sqlite3
import sys
from datetime import date

import yaml

from gemini import GeminiError, profile_text, score_with_gemini
from resume import read_resume
from scores import connect, find_score, save_score
from skills import find_skills, score_jobs


def pick_three(jobs):
    ranked = [job for job in score_jobs(jobs) if job["score"] is not None]
    return [ranked[0], ranked[len(ranked) // 2], ranked[-1]]


if __name__ == "__main__":
    with open("profile.yaml") as file:
        settings = yaml.safe_load(file)
    skills = find_skills(read_resume())
    profile = profile_text(skills, settings["roles"], settings["level"])

    database = sqlite3.connect("file:jobs.db?mode=ro", uri=True)
    database.row_factory = sqlite3.Row
    jobs = [dict(row) for row in database.execute("SELECT * FROM jobs")]
    database.close()

    with connect() as client:
        scores = client["job_match"]["scores"]
        for job in pick_three(jobs):
            print(job["title"], "|", job["company"])
            result = find_score(scores, job["link"])
            if result:
                print("  Already saved, Gemini not called")
            else:
                try:
                    result = score_with_gemini(profile, job)
                except GeminiError as error:
                    print("  Gemini failed:", error)
                    continue
                result["scored_on"] = date.today().isoformat()
                save_score(scores, job["link"], result)

            known = {skill.lower() for skill in skills}
            extra = [s for s in result["matched_skills"] if s.lower() not in known]
            print("  Keyword score:", job["score"], "| Gemini score:", result["score"],
                  "| Similarity:", result["similarity"])
            print("  Keywords matched/missing:", len(job["have"]), "/", len(job["missing"]),
                  "| Gemini:", len(result["matched_skills"]), "/", len(result["missing_skills"]))
            print("  Matched skills that are not in the list we sent:", len(extra))
            if "--details" in sys.argv:
                print("  Matched:", ", ".join(result["matched_skills"]))
                print("  Missing:", ", ".join(result["missing_skills"]))
                print("  Reason:", result["reason"])
        print("Scores saved in MongoDB:", scores.count_documents({}))
