"""The dashboard as a website. It reads the jobs, and only writes the number of login tries."""
from datetime import date, datetime, timedelta, timezone
from functools import lru_cache
from pathlib import Path
from typing import Annotated

from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from pymongo.errors import PyMongoError

from database import connect, load_jobs
from groups import is_startup
from login import (
    COOKIE, STAY_SIGNED_IN, clear_guesses, get_password, is_right, is_signed_in, make_cookie,
    may_guess,
)
from make_page import build_page
from scores import add_saved_scores
from skills import score_jobs, use_gemini_scores

INDIA = timezone(timedelta(hours=5, minutes=30))
LOGIN_PAGE = Path(__file__).with_name("login_template.html")
SIGN_OUT = '<form method="post" action="/logout" class="wrap"><button class="mark">Sign out</button></form>'
HEADERS = {
    "Cache-Control": "no-store",  # browsers must not keep a copy of the page
    "X-Frame-Options": "DENY",  # other sites can't show this page inside theirs
    "X-Robots-Tag": "noindex",  # search engines shouldn't list it
}

# FastAPI's automatic help pages are off, because this site is only for me.
app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)


@lru_cache
def get_database():
    """Connect once, then use the same connection for every visit."""
    return connect()["job_match"]


def dashboard_page(database, today):
    """Build the page from what the hourly update has already saved."""
    settings = database["settings"].find_one({"_id": "settings"})
    if not settings:
        raise ValueError("no settings in MongoDB")
    jobs = load_jobs(database["jobs"], (today - timedelta(days=2)).isoformat())
    for job in jobs:
        job["startup"] = is_startup(job["company"], settings.get("startups") or [])

    skills = set(settings.get("skills") or [])
    if skills:
        jobs = score_jobs(jobs, skills)
        add_saved_scores(jobs, database["scores"])
        jobs = use_gemini_scores(jobs, skills)

    last = max((job["last_seen"] for job in jobs), default=None)
    updated = date.fromisoformat(last).strftime("%d %b %Y") if last else "more than 2 days ago"
    return build_page(jobs, today.isoformat(), updated)


def login_page(message="", status=200):
    page = LOGIN_PAGE.read_text(encoding="utf-8").replace("[[MESSAGE]]", message)
    return HTMLResponse(page, status)


def is_this_computer(request):
    return request.url.hostname in ("127.0.0.1", "localhost")


@app.middleware("http")
async def add_headers(request, call_next):
    reply = await call_next(request)
    reply.headers.update(HEADERS)
    return reply


@app.exception_handler(PyMongoError)
@app.exception_handler(ValueError)
def show_problem(request, error):
    # Log only the kind of error: the full message can contain the server name.
    print("The dashboard had a problem:", type(error).__name__)
    return HTMLResponse("JobRadar isn't available right now. Try again soon.", 503)


@app.get("/")
def home(request: Request):
    if not is_signed_in(request.cookies.get(COOKIE), get_password()):
        return login_page()
    page = dashboard_page(get_database(), datetime.now(INDIA).date())
    return HTMLResponse(page.replace("</main>", SIGN_OUT + "</main>"))


@app.post("/login")
def login(request: Request, password: Annotated[str, Form(max_length=200)] = ""):
    right_password = get_password()
    guesses = get_database()["login_guesses"]
    if not may_guess(guesses):
        return login_page("Too many tries. Wait 15 minutes, then try again.", 429)
    if not is_right(password, right_password):
        return login_page("That password isn't right.", 401)
    clear_guesses(guesses)
    reply = RedirectResponse("/", 303)
    reply.set_cookie(
        COOKIE, make_cookie(right_password), max_age=STAY_SIGNED_IN,
        httponly=True, samesite="lax", secure=not is_this_computer(request),
    )
    return reply


@app.post("/logout")
def logout():
    reply = RedirectResponse("/", 303)
    reply.delete_cookie(COOKIE)
    return reply
