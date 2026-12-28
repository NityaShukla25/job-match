import re

INDIA_PLACES = [
    "India",
    # states
    "Andhra Pradesh", "Assam", "Bihar", "Chhattisgarh", "Goa", "Gujarat",
    "Haryana", "Himachal Pradesh", "Jharkhand", "Karnataka", "Kerala",
    "Madhya Pradesh", "Maharashtra", "Odisha", "Orissa", "Punjab",
    "Rajasthan", "Tamil Nadu", "Telangana", "Uttar Pradesh", "Uttarakhand",
    "West Bengal",
    # cities that are often written without a state
    "Ahmedabad", "Bangalore", "Bengaluru", "Bhubaneswar", "Chandigarh",
    "Chennai", "Coimbatore", "Delhi", "Gurgaon", "Gurugram", "Hyderabad",
    "Indore", "Jaipur", "Kochi", "Kolkata", "Lucknow", "Mumbai", "Noida",
    "Pune",
]

INDIA_PATTERN = re.compile(r"\b(" + "|".join(INDIA_PLACES) + r")\b", re.IGNORECASE)


def is_in_india(location):
    return bool(INDIA_PATTERN.search(location))

SAME_MEANING = {
    "developer": "engineer",
    "front end": "frontend",
    "back end": "backend",
    "fullstack": "full stack",
    "machine learning": "ml",
    "swe": "software engineer",
    "fde": "forward deployed engineer",
}


def simplify(text):
    text = re.sub(r"[^a-z0-9]+", " ", text.lower())
    for word, replacement in SAME_MEANING.items():
        text = re.sub(rf"\b{word}\b", replacement, text)
    return set(text.split())


def matches_role(title, roles):
    title_words = simplify(title)
    for role in roles:
        if simplify(role).issubset(title_words):
            return True
    return False


SENIOR_TITLE = re.compile(
    r"\b(senior|sr|staff|lead|principal|manager|head|director|architect|ii|iii|iv|[2-9])\b",
    re.IGNORECASE,
)
INTERN_TITLE = re.compile(r"\b(intern|internship|trainee|apprentice)\b", re.IGNORECASE)
FRESHER_TEXT = re.compile(
    r"\b(freshers?|new grads?|recent graduates?|20\d\d graduates?|entry[- ]level)\b",
    re.IGNORECASE,
)
YEARS_TEXT = re.compile(
    r"\b(\d+)\s*\+?\s*(?:(?:-|–|to)\s*\d+\s*\+?\s*)?(?:years?|yrs?)\b", re.IGNORECASE
)


def experience_level(title, description):
    if SENIOR_TITLE.search(title):
        return "needs experience"
    if INTERN_TITLE.search(title):
        return "fresher"

    years = [int(number) for number in YEARS_TEXT.findall(description)]
    if 0 in years:
        return "fresher"
    if years and max(years) >= 2:
        return "needs experience"
    if years:
        return "about 1 year"
    if FRESHER_TEXT.search(description):
        return "fresher"
    return "not stated"


UNPAID_TEXT = re.compile(
    r"\bunpaid (intern|internship|role|position|job)\b"
    r"|\b(internship|role|position) is unpaid\b"
    r"|\b(no|without) (stipend|pay)\b",
    re.IGNORECASE,
)
PAY_TEXT = re.compile(r"₹|\b(INR|LPA|stipend|CTC)\b", re.IGNORECASE)


def pay_status(description):
    if UNPAID_TEXT.search(description):
        return "unpaid"
    if PAY_TEXT.search(description):
        return "mentioned"
    return "not stated"
