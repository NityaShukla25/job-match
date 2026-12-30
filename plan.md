# JobRadar: the project explained

This file explains what the project does, how each part works, and what is left to do. For setup steps, see `README.md`.

*Last updated: 29 December 2026*

## 1. What the project does

JobRadar looks for software jobs in India that suit a fresher. Every hour it:

1. Collects jobs from public company job boards
2. Keeps only the jobs that match my preferences
3. Saves them in an online database
4. Scores each job against my skills
5. Shows them on a dashboard
6. Emails me the new jobs that suit me

## 2. How it works, step by step

```mermaid
flowchart TD
    T[Timer: every hour] --> M[main.py]
    M --> A[Collect jobs<br>fetch_jobs.py]
    A --> B[Filter jobs<br>filters.py]
    B --> C[(MongoDB<br>jobs)]
    C --> D[Keyword score<br>skills.py]
    D --> E[Gemini score<br>scores.py + gemini.py]
    E <--> S[(MongoDB<br>scores)]
    E --> F[Dashboard<br>make_page.py]
    F --> G[jobs.html]
    E --> H[Email good new jobs<br>send_email.py]
```

### Step 1: Collect

`fetch_jobs.py` asks three job board services for their open jobs: Greenhouse, Lever and Ashby. Each has a public **API**, a web address that programs can ask for data. No login is needed. My settings list 82 companies.

Each service names things differently, so the code turns every job into the same five fields: title, company, location, link and description. `clean_text.py` removes HTML code from the descriptions.

If a company's board is slow or broken, it is skipped until the next run.

### Step 2: Filter

`filters.py` uses plain rules, not AI. A job is kept only if it passes all four:

| Rule | How it decides |
|---|---|
| Location | Mentions India, or an Indian state or city in the list |
| Role | The title contains the words of one of my target roles |
| Experience | Hides titles such as "Senior" or "Lead", and jobs asking for 2 or more years |
| Pay | Hides jobs that say they are unpaid |

Usually about 25 jobs are left out of more than 9,000.

### Step 3: Save

`database.py` saves the jobs in **MongoDB Atlas**, an online database. The job's link is its ID, so the same job can't be saved twice.

Each job also has three dates:

- `first_seen`: when it was found. This decides whether it is marked "New".
- `last_seen`: when it was last on the job board. Jobs not seen for more than two days leave the dashboard.
- `emailed`: when it was emailed, so it is never sent twice.

### Step 4: Score

Every job gets a score out of 100. There are two ways to score:

| | Gemini (main) | Keywords (fallback) |
|---|---|---|
| How | Google's AI reads the job and compares it with my skills, roles and level | Counts how many of the job's skills are in my resume |
| Gives a reason | Yes | No |
| Files | `gemini.py`, `scores.py` | `skills.py` |

**Gemini** uses two models:

- `gemini-3.5-flash-lite` gives the score, matched skills, missing skills and a short reason.
- `gemini-embedding-001` measures how similar the job is to my profile. This is saved but not shown, because it was almost the same for every job.

Each job is sent to Gemini **only once**, and the answer is saved. If Gemini is busy, the app waits 20 seconds and tries once more. After three failed jobs in a row, it stops asking until the next run.

**Keywords** looks for 56 common skills:

```
score = skills in both / skills the job mentions x 100
```

A job that mentions fewer than 5 skills shows "Not enough information".

AI can make mistakes, so Gemini's skill lists are checked against my resume before they are shown.

### Step 5: Show

`make_page.py` fills in `page_template.html` and creates `jobs.html`, the dashboard. It has:

- Job cards with the score, reason, and matched and missing skills
- Search, and filters for role, city, startups and experience
- Tabs for All, New, Saved and Applied
- A greeting and a different line each day

Each score is labelled "Gemini" or "Keywords". Saved and Applied marks are kept in the browser, not in the database.

### Step 6: Email

`send_email.py` sends one email through **Brevo** when there are new, suitable jobs. A job is emailed if:

- it hasn't been emailed before,
- it was seen in today's update, and
- its score is 70 or more.

If Gemini hasn't scored a new job, the email waits until the next day and then uses the keyword score. Jobs are marked as emailed only after Brevo accepts the email.

### The timer

On my Mac, **launchd** runs `main.py` at 17 minutes past every hour. If the Mac was asleep, it runs once after waking. A lock stops two updates from running at the same time.

## 3. Every file

### The app

| File | What it does |
|---|---|
| `main.py` | Runs all the steps in order |
| `fetch_jobs.py` | Collects jobs from the job boards |
| `clean_text.py` | Turns HTML into plain text |
| `filters.py` | Checks location, role, experience and pay |
| `database.py` | Connects to MongoDB; saves and loads jobs |
| `settings.py` | Gets keys, settings and skills, on my Mac or on a server |
| `upload_settings.py` | Copies my settings and skill names to MongoDB, without my name or resume |
| `resume.py` | Reads the text from `resume.pdf` |
| `skills.py` | Finds skills, works out the keyword score, checks Gemini's lists |
| `gemini.py` | Asks Gemini for a score and similarity |
| `scores.py` | Makes sure each job is scored once, and saves the result |
| `groups.py` | Sorts jobs by role and city, and marks startups |
| `make_page.py` | Builds the dashboard |
| `page_template.html` | The dashboard's design, filters and buttons |
| `send_email.py` | Chooses the jobs to email and sends them |

### Tests and tools

| File | What it does |
|---|---|
| `test_*.py` | 65 tests that check the code still works |
| `try_gemini.py` | Compares Gemini and keyword scores for three jobs |
| `try_mongo.py` | Saves, reads and deletes a made-up score to test MongoDB |

### Settings and documents

| File | What it does |
|---|---|
| `profile.example.yaml` | Example settings for anyone who copies the project |
| `requirements.txt` | The Python libraries to install |
| `README.md` | How to set up and run the project |
| `CLAUDE.md` | Instructions for the AI assistant that writes the code |
| `.gitignore` | Lists the files that must not go to GitHub |

### Private files, never uploaded to GitHub

| File | What it holds |
|---|---|
| `.env` | Keys and the database address |
| `profile.yaml` | My name, target roles, companies and settings |
| `resume.pdf` | My resume |
| `jobs.html` | The finished dashboard |
| `jobs.db` | The old SQLite database, kept as a backup |

## 4. Tools used

| Tool | Why |
|---|---|
| Python | The main language |
| HTML, CSS, JavaScript | The dashboard |
| requests | Calls the job boards, Gemini and Brevo |
| Beautiful Soup | Cleans HTML |
| PyYAML | Reads the settings file |
| pypdf | Reads the resume |
| python-dotenv | Reads the keys from `.env` |
| PyMongo and MongoDB Atlas | Store jobs and scores |
| Gemini API | Scores the jobs |
| Brevo | Sends the emails |
| pytest | Runs the tests |
| launchd | Runs the app every hour |

## 5. Privacy

| Service | What it receives |
|---|---|
| Job boards | Only a request for their public jobs |
| Gemini | Skill names, target roles, level and the job text |
| MongoDB Atlas | Job details, scores, reasons, matched and missing skills, and a copy of my settings and skill names |
| Brevo | My email address and the job email |

My resume text and name are not sent to Gemini. On its free tier, Google may use what it receives, and people may read it.

The project does not scrape LinkedIn or get around logins or blocks.

## 6. When something goes wrong

| Problem | What happens |
|---|---|
| A job board doesn't answer | It is skipped and tried again next time |
| MongoDB can't be reached | The update stops and the last dashboard stays |
| Gemini is busy | The keyword score is shown, and Gemini is asked again next time |
| Brevo refuses the email | The jobs stay unsent and are tried again next time |
| Two updates start together | The second one stops |

## 7. Progress

### Done

- [x] Collect jobs from three job board services
- [x] Filter by location, role, experience and pay
- [x] Dashboard with search, filters, Saved and Applied
- [x] Keyword scoring against my resume
- [x] Gemini scoring, with keywords as the fallback
- [x] Jobs and scores in MongoDB Atlas
- [x] Email for new jobs that score 70 or more
- [x] Hourly updates while my Mac is awake
- [x] Ready for a server: keys from environment variables, and settings and skill names from MongoDB when the local files are missing

### Later

- [ ] **GitHub Actions:** run the updates even when my Mac is off
- [ ] **Vercel:** open the dashboard from anywhere, with a login because it shows my name and skill gaps

## 8. Known limits

- It finds jobs only at the companies in my settings.
- The filters use simple rules, so they can miss a good job or keep a wrong one.
- A score is a guide, not my chance of getting the job. Read the full job post before applying.
- Free Gemini models are sometimes busy.
- If my resume changes, saved Gemini scores stay the same until they are redone.
- Saved and Applied marks exist only in the browser where I made them.
