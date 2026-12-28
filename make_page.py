from html import escape

PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="refresh" content="3600">
<title>My job matches</title>
<style>
  :root {{ color-scheme: light dark; --bg: #f5f6f8; --card: #fff; --text: #1c2430; --soft: #5b6675; --line: #dfe3e9; --main: #1a5fd0; --new: #b3400e; --good: #146c43; }}
  @media (prefers-color-scheme: dark) {{ :root {{ --bg: #14181e; --card: #1e242c; --text: #e8ecf1; --soft: #a3aebb; --line: #333c47; --main: #82b1ff; --new: #ffa06b; --good: #6fd3a0; }} }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; background: var(--bg); color: var(--text); font: 16px/1.5 system-ui, sans-serif; }}
  main {{ max-width: 760px; margin: 0 auto; padding: 32px 16px 64px; }}
  h1 {{ margin: 0; font-size: 28px; }}
  .soft {{ color: var(--soft); margin: 4px 0 20px; }}
  .tools {{ display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 20px; }}
  input, select {{ font: inherit; color: inherit; background: var(--card); border: 1px solid var(--line); border-radius: 8px; padding: 8px 12px; }}
  input {{ flex: 1 1 220px; }}
  .job {{ background: var(--card); border: 1px solid var(--line); border-radius: 10px; padding: 16px; margin-bottom: 12px; }}
  .job[hidden] {{ display: none; }}
  h2 {{ margin: 0; font-size: 18px; }}
  a {{ color: var(--main); }}
  .job p {{ margin: 4px 0 0; }}
  .new {{ color: var(--new); font-weight: 700; font-size: 14px; }}
  .fresher {{ color: var(--good); font-weight: 600; }}
</style>
</head>
<body>
<main>
<h1>My job matches</h1>
<p class="soft">{count} jobs, {new_count} new. Last updated {updated}.</p>
<div class="tools">
  <input id="search" type="search" placeholder="Search title, company or city" aria-label="Search jobs">
  <select id="level" aria-label="Experience">
    <option value="">All experience levels</option>
    <option value="fresher">Fresher</option>
    <option value="about 1 year">About 1 year</option>
    <option value="not stated">Not stated</option>
  </select>
</div>
{cards}
<p id="empty" class="soft" hidden>No jobs match. Try a different search.</p>
</main>
<script>
  const search = document.getElementById("search");
  const level = document.getElementById("level");
  function update() {{
    let shown = 0;
    for (const job of document.querySelectorAll(".job")) {{
      const fits = job.innerText.toLowerCase().includes(search.value.trim().toLowerCase())
        && (!level.value || job.dataset.level === level.value);
      job.hidden = !fits;
      if (fits) shown += 1;
    }}
    document.getElementById("empty").hidden = shown > 0;
  }}
  search.addEventListener("input", update);
  level.addEventListener("input", update);
  update();
</script>
</body>
</html>
"""

CARD = """<article class="job" data-level="{level}">
  {new}
  <h2><a href="{link}" target="_blank" rel="noopener">{title}</a></h2>
  <p>{company} &middot; {location}</p>
  <p class="{level_class}">Experience: {level}</p>
</article>"""


def company_name(name):
    name = name.replace(" Job Board", "").replace(" Careers", "").strip()
    return name[:1].upper() + name[1:]


def build_page(jobs, today, updated):
    cards = []
    new_count = 0
    for job in jobs:
        is_new = job["first_seen"] == today
        new_count += is_new
        cards.append(CARD.format(
            new='<span class="new">NEW</span>' if is_new else "",
            title=escape(job["title"].strip()),
            company=escape(company_name(job["company"])),
            location=escape(job["location"].strip()),
            link=escape(job["link"]),
            level=escape(job["level"]),
            level_class="fresher" if job["level"] == "fresher" else "soft",
        ))
    return PAGE.format(
        count=len(jobs), new_count=new_count, updated=escape(updated), cards="\n".join(cards)
    )
