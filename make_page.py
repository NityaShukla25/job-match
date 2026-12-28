from html import escape
from pathlib import Path

from groups import city_groups, role_groups

TEMPLATE = Path(__file__).with_name("page_template.html")

CARD = """<article class="job" data-level="{level}" data-roles="{roles}" data-cities="{cities}" data-link="{link}" data-new="{is_new}">
  <div class="badges">{new}<span class="badge {level_class}">{level_text}</span></div>
  <h2>{title}</h2>
  <p class="company">{company}</p>
  <p class="place">{location}</p>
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
    "openai": "OpenAI",
    "cred": "CRED",
    "signoz": "SigNoz",
    "clickhouse": "ClickHouse",
    "jumpcloud": "JumpCloud",
}


def company_name(name):
    name = name.replace(" Job Board", "").replace(" Careers", "").strip()
    return COMPANY_NAMES.get(name, name[:1].upper() + name[1:])


def build_page(jobs, today, updated):
    cards = []
    new_count = 0
    for job in jobs:
        is_new = job["first_seen"] == today
        new_count += is_new
        cards.append(CARD.format(
            new='<span class="badge new">New</span>' if is_new else "",
            is_new="yes" if is_new else "no",
            level=escape(job["level"]),
            level_class="fresher" if job["level"] == "fresher" else "",
            level_text=escape(LEVEL_TEXT.get(job["level"], job["level"])),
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
    return page.replace("[[SUMMARY]]", escape(summary)).replace("[[CARDS]]", "\n".join(cards))
