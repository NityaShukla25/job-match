"""Score three saved jobs with Gemini and compare with the keyword scores.

Add --details to also see the matched and missing skills and the reasons.
"""
import sys
from datetime import date

from database import connect, load_jobs
from gemini import GeminiError, profile_text, score_with_gemini
from scores import find_score, save_score
from settings import read_local_settings
from skills import score_jobs


def pick_three(jobs, skills):
    ranked = [job for job in score_jobs(jobs, skills) if job["score"] is not None]
    return [ranked[0], ranked[len(ranked) // 2], ranked[-1]]


if __name__ == "__main__":
    settings = read_local_settings()
    skills = set(settings["skills"])
    profile = profile_text(skills, settings["roles"], settings["level"])

    with connect() as client:
        scores = client["job_match"]["scores"]
        jobs = load_jobs(client["job_match"]["jobs"], "2000-01-01")
        for job in pick_three(jobs, skills):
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
