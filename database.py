import sqlite3


def open_database(path):
    connection = sqlite3.connect(path)
    connection.execute("""
        CREATE TABLE IF NOT EXISTS jobs (
            link TEXT PRIMARY KEY,
            title TEXT,
            company TEXT,
            location TEXT,
            description TEXT,
            level TEXT,
            pay TEXT,
            first_seen TEXT,
            last_seen TEXT,
            emailed TEXT
        )
    """)
    columns = [row[1] for row in connection.execute("PRAGMA table_info(jobs)")]
    if "emailed" not in columns:
        connection.execute("ALTER TABLE jobs ADD COLUMN emailed TEXT")
    return connection


def save_job(connection, job, today):
    row = {**job, "today": today}
    found = connection.execute("SELECT 1 FROM jobs WHERE link = :link", row).fetchone()

    connection.execute("""
        INSERT INTO jobs (
            link, title, company, location, description,
            level, pay, first_seen, last_seen
        ) VALUES (
            :link, :title, :company, :location, :description,
            :level, :pay, :today, :today
        )
        ON CONFLICT (link) DO UPDATE SET
            title = :title,
            location = :location,
            description = :description,
            level = :level,
            pay = :pay,
            last_seen = :today
    """, row)
    connection.commit()

    return found is None


def load_jobs(connection, since):
    connection.row_factory = sqlite3.Row
    return connection.execute("""
        SELECT * FROM jobs
        WHERE last_seen >= :since
        ORDER BY
            first_seen DESC,
            CASE level WHEN 'fresher' THEN 1 WHEN 'about 1 year' THEN 2 ELSE 3 END,
            title
    """, {"since": since}).fetchall()


def mark_emailed(connection, jobs, today):
    for job in jobs:
        connection.execute(
            "UPDATE jobs SET emailed = ? WHERE link = ?", (today, job["link"])
        )
    connection.commit()
