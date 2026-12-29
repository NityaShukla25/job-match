from html import escape
from pathlib import Path

from groups import city_groups, role_groups

TEMPLATE = Path(__file__).with_name("page_template.html")

CARD = """<article class="job" data-level="{level}" data-roles="{roles}" data-cities="{cities}" data-link="{link}" data-new="{is_new}" data-startup="{is_startup}">
  <div class="top">
    <div>
      <h2>{title}</h2>
      <p class="company">{company}</p>
      <p class="place">{location}</p>
      <p class="facts">{facts}</p>
    </div>
    {score}
  </div>
  {reason}
  {skills}
  <div class="actions">
    <a class="apply" href="{link}" target="_blank" rel="noopener" aria-label="Apply for {title} at {company}">Apply</a>
    <button type="button" class="mark" data-mark="saved" aria-label="Save {title} at {company}">Save</button>
    <button type="button" class="mark" data-mark="applied" aria-label="Mark {title} at {company} as applied">Applied</button>
  </div>
</article>"""

LEVEL_TEXT = {
    "fresher": "Fresher",
    "about 1 year": "About 1 year",
    "not stated": "Experience not stated",
}

COMPANY_NAMES = {
    "hevodata": "Hevo Data",
    "aiprise": "AiPrise",
    "fampay": "FamPay",
    "interview-kickstart": "Interview Kickstart",
    "Meraki-Labs": "Meraki Labs",
    "openai": "OpenAI",
    "cred": "CRED",
    "signoz": "SigNoz",
    "clickhouse": "ClickHouse",
    "jumpcloud": "JumpCloud",
}


def company_name(name):
    name = name.replace(" Job Board", "").replace(" Careers", "").strip()
    return COMPANY_NAMES.get(name, name[:1].upper() + name[1:])


def job_facts(job, is_new):
    facts = [escape(LEVEL_TEXT.get(job["level"], job["level"]))]
    if job.get("startup"):
        facts.append("Startup")
    if is_new:
        facts.insert(0, '<span class="new">New</span>')
    return " · ".join(facts)


def score_block(job):
    if "score" not in job:
        return ""
    if job["score"] is None:
        return '<p class="score none">Not enough information</p>'
    label = escape(job.get("scored_by", "Keywords"))
    return f'<p class="score"><b>{job["score"]}<small>/100</small></b>{label}</p>'


def reason_block(job):
    if not job.get("reason"):
        return ""
    return f'<p class="reason">{escape(job["reason"])}</p>'


def skills_block(job):
    html = ""
    if job.get("score") is not None:
        # One piece of the meter for each skill the job mentions.
        pieces = '<i class="on"></i>' * len(job["have"]) + "<i></i>" * len(job["missing"])
        html += f'<div class="meter" aria-hidden="true">{pieces}</div>'
    for label, key in [("Matched", "have"), ("Missing", "missing")]:
        if job.get(key):
            items = "".join(f"<li>{escape(skill)}</li>" for skill in job[key])
            html += f'<div class="skills {key}"><b>{label}</b><ul>{items}</ul></div>'
    return html


def build_page(jobs, today, updated, name=""):
    cards = []
    new_count = 0
    for job in jobs:
        is_new = job["first_seen"] == today
        new_count += is_new
        cards.append(CARD.format(
            is_new="yes" if is_new else "no",
            is_startup="yes" if job.get("startup") else "no",
            facts=job_facts(job, is_new),
            score=score_block(job),
            reason=reason_block(job),
            skills=skills_block(job),
            level=escape(job["level"]),
            roles=escape("|".join(role_groups(job["title"]))),
            cities=escape("|".join(city_groups(job["location"]))),
            title=escape(job["title"].strip()),
            company=escape(company_name(job["company"])),
            location=escape(job["location"].strip().replace("; ", ", ")),
            link=escape(job["link"]),
        ))

    word = "job" if len(jobs) == 1 else "jobs"
    summary = f"{len(jobs)} {word}, {new_count} new. Updated {updated}"
    page = TEMPLATE.read_text(encoding="utf-8")
    return (
        page.replace("[[NAME]]", escape(name))
        .replace("[[SUMMARY]]", escape(summary))
        .replace("[[CARDS]]", "\n".join(cards))
    )
