from send_email import jobs_email

JOB = {
    "title": "SDE I",
    "company": "hevodata",
    "location": "Pune",
    "level": "fresher",
    "link": "https://example.com/job/1",
}


def test_email_lists_the_jobs():
    subject, body = jobs_email([JOB])
    assert subject == "1 new job for you"
    assert "SDE I" in body
    assert "Hevo Data - Pune" in body
    assert "https://example.com/job/1" in body


def test_subject_counts_several_jobs():
    subject, _ = jobs_email([JOB, JOB])
    assert subject == "2 new jobs for you"
