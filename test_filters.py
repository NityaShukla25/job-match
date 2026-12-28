from filters import experience_level, is_in_india, matches_role, pay_status

ROLES = ["SDE", "software engineer", "backend developer", "AI engineer", "ML engineer"]


def test_keeps_indian_locations():
    assert is_in_india("Bangalore, India")
    assert is_in_india("bengaluru")
    assert is_in_india("Noida, Uttar Pradesh")
    assert is_in_india("United States; Pune")


def test_drops_other_locations():
    assert not is_in_india("Indiana, US")
    assert not is_in_india("Jakarta, Indonesia")
    assert not is_in_india("Remote")


def test_keeps_my_roles():
    assert matches_role("SDE I", ROLES)
    assert matches_role("Back-end Engineer - Payments", ROLES)
    assert matches_role("AI Product Engineer", ROLES)
    assert matches_role("Machine Learning Engineer", ROLES)


def test_drops_other_roles():
    assert not matches_role("Sales Engineer", ROLES)
    assert not matches_role("Talent Acquisition Intern", ROLES)
    assert not matches_role("Engineering Manager - Backend", ROLES)


def test_finds_fresher_jobs():
    assert experience_level("SDE I", "0-1 years in software") == "fresher"
    assert experience_level("Associate SDE", "Freshers welcome") == "fresher"
    assert experience_level("Software Engineer", "2027 graduates only") == "fresher"


def test_intern_title_wins_over_years():
    description = "Work with people who have 10 years of experience"
    assert experience_level("Software Engineer Intern", description) == "fresher"


def test_finds_experienced_jobs():
    assert experience_level("Senior Software Engineer", "") == "needs experience"
    assert experience_level("SDE II", "") == "needs experience"
    assert experience_level("Software Engineer", "3-5 years") == "needs experience"
    assert experience_level("Software Engineer", "2+ years") == "needs experience"


def test_highest_requirement_counts():
    description = "2+ years of coding and 1+ years of Go"
    assert experience_level("Software Engineer", description) == "needs experience"


def test_zero_years_is_fresher():
    description = "0-1 years. Our team has 10 years of experience"
    assert experience_level("Software Engineer", description) == "fresher"


def test_one_year_has_its_own_label():
    assert experience_level("Software Engineer", "1-3 years") == "about 1 year"


def test_experience_can_be_missing():
    assert experience_level("Software Engineer", "") == "not stated"


def test_pay_status():
    assert pay_status("This is an unpaid internship") == "unpaid"
    assert pay_status("Stipend: 20,000 per month") == "mentioned"
    assert pay_status("You can take unpaid leave") == "not stated"
