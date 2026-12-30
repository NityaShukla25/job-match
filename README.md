# JobRadar

JobRadar checks company job boards every hour (or whenever you run it), keeps the software jobs in India that suit you, and compares each one with your resume. You see the results on a dashboard that runs on your own computer.

It filters jobs with plain Python rules and stores them in a free MongoDB Atlas database. Scores come from Google's Gemini if you add a free API key, and from keyword matching if you don't or if Gemini is busy.

## What it does

- Collects jobs from public Greenhouse, Lever and Ashby job boards
- Filters by location in India, role, experience and pay
- Gives each job a score out of 100, with matched and missing skills, and a short reason when Gemini scored it
- Shows the jobs on a dashboard with search, filters, and Save and Applied buttons
- Marks new jobs and startups
- Can email you new jobs that score 70 or more (optional, off by default)

## Run it on your computer

You need [Python 3](https://www.python.org/downloads/) and [Git](https://git-scm.com/downloads). The project was built and tested on macOS with Python 3.14.

**1. Get the code**

```bash
git clone https://github.com/NityaShukla25/job-radar.git
cd job-radar
```

**2. Install the libraries**

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

On Windows, use `python` instead of `python3`, and `.venv\Scripts\python` instead of `.venv/bin/python` here and below.

**3. Add your settings**

```bash
cp profile.example.yaml profile.yaml
```

Open `profile.yaml` and set your name, roles and companies. The comments in the file explain each setting.

**4. Add your resume**

Save it in the project folder as `resume.pdf`. It must contain real text, not a scanned picture. Without a resume the dashboard still works, but jobs have no skill match.

**5. Connect a database**

Create a free cluster on [MongoDB Atlas](https://www.mongodb.com/atlas), add a database user, and allow your IP address under Network Access. Then create a file named `.env` in the project folder with your connection string:

```
MONGODB_URI=mongodb+srv://<username>:<password>@<cluster>.mongodb.net/
```

Never share `.env` or add it to Git.

**6. Run it**

```bash
.venv/bin/python main.py
```

**7. Open the dashboard**

Open `jobs.html` in your browser. On a Mac:

```bash
open jobs.html
```

Run `main.py` again whenever you want fresh jobs. Your Saved and Applied marks are kept in the browser, so use the same browser each time.

## Optional extras

### Gemini scores

Create a free key in [Google AI Studio](https://aistudio.google.com/api-keys) and add it to `.env`:

```
GEMINI_API_KEY=your-key
```

Each job is scored once and the result is saved. Read [Privacy](#privacy) first to see what is sent.

### Update every hour (macOS)

Create `~/Library/LaunchAgents/com.jobmatch.hourly.plist` with the text below. Replace `/path/to/job-radar` with your project folder in all three places.

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>com.jobmatch.hourly</string>
  <key>ProgramArguments</key>
  <array>
    <string>/path/to/job-radar/.venv/bin/python</string>
    <string>/path/to/job-radar/main.py</string>
  </array>
  <key>WorkingDirectory</key><string>/path/to/job-radar</string>
  <key>StartCalendarInterval</key>
  <dict><key>Minute</key><integer>17</integer></dict>
</dict>
</plist>
```

Then turn it on:

```bash
launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/com.jobmatch.hourly.plist
```

It runs at 17 minutes past each hour. If your Mac was asleep, it runs once when it wakes. To turn it off:

```bash
launchctl bootout gui/$(id -u)/com.jobmatch.hourly
```

On Linux you can use cron, and on Windows Task Scheduler. Set the project folder as the working directory.

### Email alerts (Brevo)

You get one email when new jobs score 70 or more. Each job is emailed once.

1. Create a free [Brevo](https://www.brevo.com/) account, verify your address as a sender, and create an API key.
2. Add these lines to `.env`:

   ```
   EMAIL_ADDRESS=you@example.com
   BREVO_API_KEY=your-key
   ```

3. Send yourself a test: `.venv/bin/python send_email.py`
4. Set `email_alerts: true` in `profile.yaml`.

A new job without a Gemini score waits until the next day, then its keyword score is used. To change the cut-off, edit `GOOD_SCORE` in `send_email.py`.

## Architecture

```mermaid
flowchart TD
    A[Greenhouse, Lever and Ashby APIs] -->|JSON| B[fetch_jobs.py<br>one common job format]
    P[profile.yaml<br>your settings] --> C
    B --> C[filters.py<br>location, role, experience, pay]
    C --> D[(MongoDB Atlas<br>jobs)]
    D --> E[skills.py<br>keyword score]
    D --> K[scores.py + gemini.py<br>Gemini score, once per job]
    F -->|skill names only| K
    K <--> L[(MongoDB Atlas<br>scores)]
    K --> G
    R[resume.pdf] --> F[resume.py<br>reads the text] --> E
    E --> G[make_page.py + page_template.html]
    G --> H[jobs.html<br>dashboard]
    H <--> I[Browser storage<br>Saved and Applied]
    E -.->|optional| J[send_email.py]
```

`main.py` runs these steps in order. If one job board doesn't answer, it is skipped and the rest continue. On macOS and Linux, a lock stops two updates from running at the same time.

| File | Job |
|---|---|
| `main.py` | Runs everything |
| `fetch_jobs.py` | Gets jobs from the three job board APIs |
| `clean_text.py` | Turns HTML descriptions into plain text |
| `filters.py` | Checks location, role, experience and pay |
| `database.py` | Saves jobs and remembers which are new |
| `gemini.py` | Asks Gemini for a score, skills, reason and similarity |
| `scores.py` | Scores each job with Gemini once and saves the result |
| `try_gemini.py` | Compares Gemini and keyword scores for three jobs |
| `try_mongo.py` | Checks the MongoDB connection with a made-up score |
| `settings.py` | Gets keys and settings from local files, or from the server's environment and MongoDB |
| `upload_settings.py` | Copies your settings and skill names to MongoDB for a server to use |
| `resume.py` | Reads the text from `resume.pdf` |
| `skills.py` | Finds skills, works out the keyword score, and checks Gemini's skill lists |
| `groups.py` | Sorts jobs by role and city, and marks startups |
| `make_page.py` | Builds the dashboard from the template |
| `page_template.html` | The dashboard's design and buttons |
| `send_email.py` | Picks new, suitable jobs and sends the optional email |
| `test_*.py` | Tests |

### How the score works

The label under each score says where it came from.

**Gemini** reads the job text and compares it with your skill names, target roles and level. If it is busy, the program tries once more, then waits for the next run. Matched skills are checked against your resume before they are shown.

**Keywords** is the fallback. The program looks for more than 50 common skills in the job description and in your resume.

```
score = skills in both / skills the job mentions x 100
```

A job that mentions fewer than 5 skills shows "Not enough information" instead of a score. This score compares skills only. Neither score is your chance of getting the job. To add a skill, add one line to `SKILLS` in `skills.py`.

## Tech stack

**Languages:** Python, JavaScript, HTML, CSS

| Tool | Used for |
|---|---|
| [requests](https://requests.readthedocs.io/) | Calling the job board and Gemini APIs |
| [Gemini API](https://aistudio.google.com/docs) | Scoring jobs (`gemini-3.5-flash-lite`, `gemini-embedding-001`) |
| [Beautiful Soup](https://www.crummy.com/software/BeautifulSoup/) | Cleaning HTML |
| [PyYAML](https://pyyaml.org/) | Reading `profile.yaml` |
| [pypdf](https://pypdf.readthedocs.io/) | Reading the resume |
| [python-dotenv](https://pypi.org/project/python-dotenv/) | Reading `.env` |
| [MongoDB Atlas](https://www.mongodb.com/atlas) and [PyMongo](https://pymongo.readthedocs.io/) | Storing jobs and scores |
| [pytest](https://docs.pytest.org/) | Tests |

## Run the tests

```bash
.venv/bin/python -m pytest
```

The database tests use temporary collections in your MongoDB database and delete them afterwards. They are skipped if `MONGODB_URI` isn't set.

## Privacy

Your resume, name and passwords stay on your computer. Your other settings do too, unless you run `upload_settings.py`, which copies your skill names, roles, level, companies and alert settings to your MongoDB. Job details and scores, including matched and missing skills, are stored in your own MongoDB Atlas database. Git ignores `resume.pdf`, `profile.yaml`, `.env`, `jobs.db` and `jobs.html`. `main.py` only contacts the job boards, MongoDB Atlas, and Brevo if you turn on email. If you add a Gemini key, your skill names, target roles, level and the job texts are sent to Google. On the free tier, Google may use that data and people may read it. Your resume text and name are not sent.

## Limits

- It only finds jobs at the companies listed in your `profile.yaml`.
- It only keeps jobs in India. To change that, edit `is_in_india` in `filters.py`.
- Experience and skills are found with simple rules, so read the full job post before you apply.
- It does not scrape LinkedIn or sites that don't allow it.
