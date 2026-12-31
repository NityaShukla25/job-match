"""Password login for the dashboard: check the password, limit guesses, remember the browser."""
import hashlib
import hmac
import time
from functools import lru_cache

from settings import get_key

COOKIE = "jobradar_login"
STAY_SIGNED_IN = 30 * 24 * 60 * 60  # 30 days, in seconds
MIN_LENGTH = 12  # a shorter password is refused, so the site can't open with a weak one
MAX_GUESSES = 10  # tries allowed, from everyone together...
WINDOW = 15 * 60  # ...in each 15 minutes


def get_password():
    password = get_key("DASHBOARD_PASSWORD")
    if len(password) < MIN_LENGTH:
        raise ValueError(f"DASHBOARD_PASSWORD is missing or shorter than {MIN_LENGTH} characters")
    return password


@lru_cache(maxsize=1)
def signing_key(password):
    """A secret made from the password. scrypt is slow on purpose, which makes guessing slow."""
    return hashlib.scrypt(password.encode(), salt=b"jobradar-cookie", n=2**14, r=8, p=1)


def sign(expires, password):
    return hmac.new(signing_key(password), str(expires).encode(), hashlib.sha256).hexdigest()


def make_cookie(password, now=None):
    """The date the login ends, plus a signature that only this site can make."""
    expires = int(now or time.time()) + STAY_SIGNED_IN
    return f"{expires}.{sign(expires, password)}"


def is_signed_in(cookie, password, now=None):
    expires, _, signature = (cookie or "").partition(".")
    if not (expires.isascii() and expires.isdigit()):
        return False
    if not hmac.compare_digest(signature.encode(), sign(expires, password).encode()):
        return False
    return int(expires) > (now or time.time())


def may_guess(guesses, now=None):
    """Count this try in MongoDB. Returns False once there have been too many."""
    window = int(now or time.time()) // WINDOW
    guesses.update_one({"_id": window}, {"$inc": {"count": 1}}, upsert=True)
    return guesses.find_one({"_id": window})["count"] <= MAX_GUESSES


def is_right(guess, password):
    return hmac.compare_digest(guess.encode(), password.encode())


def clear_guesses(guesses):
    guesses.delete_many({})
