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
