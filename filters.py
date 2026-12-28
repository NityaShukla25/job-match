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
