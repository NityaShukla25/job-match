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
            last_seen TEXT
        )
    """)
    return connection


def save_job(connection, job, today):
    row = {**job, "today": today}
    found = connection.execute("SELECT 1 FROM jobs WHERE link = :link", row).fetchone()

    connection.execute("""
        INSERT INTO jobs VALUES (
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
