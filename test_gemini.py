import json

import pytest

import gemini

GOOD = {"score": 60, "matched_skills": ["Python"], "missing_skills": [], "reason": "Fits."}


def answer(monkeypatch, value):
    reply = {"steps": [{"type": "model_output", "content": [{"text": value}]}]}
    monkeypatch.setattr(gemini, "call_gemini", lambda address, body: reply)


def test_profile_has_only_level_roles_and_skills():
    text = gemini.profile_text({"SQL", "Python"}, ["backend"], "fresher")
    assert text == "Level: fresher. Looking for: backend. Skills: Python, SQL."


def test_good_answer_is_returned(monkeypatch):
    answer(monkeypatch, json.dumps(GOOD))
    assert gemini.get_fit("me", "job") == GOOD


@pytest.mark.parametrize("value", [
    "", "not json", "[]", json.dumps({"score": 60}), json.dumps({**GOOD, "score": 140}),
])
def test_bad_answer_is_an_error(monkeypatch, value):
    answer(monkeypatch, value)
    with pytest.raises(gemini.GeminiError):
        gemini.get_fit("me", "job")
