from groups import city_groups, is_startup, role_groups


def test_both_names_of_a_city_are_one_city():
    assert city_groups("Bangalore, India") == ["Bengaluru"]
    assert city_groups("bengaluru") == ["Bengaluru"]


def test_job_can_have_several_cities():
    assert city_groups("Delhi, India; Mumbai, India; Bangalore - Remote") == [
        "Bengaluru", "Delhi", "Mumbai", "Remote",
    ]


def test_unknown_city_is_other():
    assert city_groups("India") == ["Other"]


def test_role_groups():
    assert role_groups("SDE I") == ["Software"]
    assert role_groups("Back-end Developer") == ["Backend"]
    assert role_groups("Full Stack Machine Learning Engineer") == ["AI / ML", "Full stack"]
    assert role_groups("Software Engineer - Intern") == ["Software", "Internship"]


def test_startup_names_match_in_any_spelling():
    startups = ["Hevo Data", "Meraki Labs"]
    assert is_startup("hevodata", startups)
    assert is_startup("Meraki-Labs", startups)
    assert not is_startup("GitLab", startups)
