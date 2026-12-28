import re

from filters import INTERN_TITLE, simplify

ROLE_WORDS = {
    "AI / ML": [{"ai"}, {"ml"}],
    "Backend": [{"backend"}],
    "Forward deployed": [{"forward", "deployed"}],
    "Frontend": [{"frontend"}],
    "Full stack": [{"full", "stack"}],
    "Software": [{"software"}, {"sde"}],
}

CITY_NAMES = {
    "Bangalore": "Bengaluru",
    "Bengaluru": "Bengaluru",
    "Gurgaon": "Gurugram",
    "Gurugram": "Gurugram",
    "Remote": "Remote",
}
for city in [
    "Ahmedabad", "Bhubaneswar", "Chandigarh", "Chennai", "Coimbatore", "Delhi",
    "Hyderabad", "Indore", "Jaipur", "Kochi", "Kolkata", "Lucknow", "Mumbai",
    "Noida", "Pune",
]:
    CITY_NAMES[city] = city


def is_startup(company, startups):
    def plain(name):
        return re.sub(r"[^a-z0-9]", "", name.lower())

    return plain(company) in {plain(name) for name in startups}


def role_groups(title):
    words = simplify(title)
    groups = []
    for group, choices in ROLE_WORDS.items():
        if any(choice.issubset(words) for choice in choices):
            groups.append(group)
    if INTERN_TITLE.search(title):
        groups.append("Internship")
    return groups or ["Other"]


def city_groups(location):
    found = {
        name for word, name in CITY_NAMES.items()
        if re.search(rf"\b{word}\b", location, re.IGNORECASE)
    }
    return sorted(found) or ["Other"]
