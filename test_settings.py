import pytest

import settings

LOCAL = {"name": "Sam", "roles": ["backend"], "level": "fresher", "skills": ["SQL"], "extra": "private"}


class FakeCollection:
    def __init__(self, saved=None):
        self.saved = saved

    def find_one(self, query):
        return self.saved


def test_server_copy_leaves_out_the_name():
    assert settings.server_copy(LOCAL) == {"roles": ["backend"], "level": "fresher", "skills": ["SQL"]}


def test_server_uses_the_copy_in_mongodb(tmp_path):
    saved = {"_id": "settings", "skills": ["SQL"]}
    assert settings.load_settings(FakeCollection(saved), tmp_path) == saved


def test_missing_settings_give_a_clear_error(tmp_path):
    with pytest.raises(ValueError, match="upload_settings.py"):
        settings.load_settings(FakeCollection(), tmp_path)


def test_local_file_is_used_first(tmp_path):
    (tmp_path / "profile.yaml").write_text("name: Sam\nroles: [backend]\n")
    found = settings.load_settings(FakeCollection({"name": "other"}), tmp_path)
    assert found == {"name": "Sam", "roles": ["backend"], "skills": []}
