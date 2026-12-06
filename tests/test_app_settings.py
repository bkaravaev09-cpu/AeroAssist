import json

import pytest

from core.app_settings import AppSettings, SettingsStore


def test_round_trip_and_defaults(tmp_path):
    store = SettingsStore(tmp_path / "settings.json")
    assert store.load() == AppSettings()
    store.save(AppSettings(language="uk", keyboard_x=10, keyboard_y=700))
    loaded = store.load()
    assert loaded.language == "uk" and loaded.keyboard_position == (10, 700)
    assert not (tmp_path / "settings.json.tmp").exists()


@pytest.mark.parametrize(
    "content",
    [
        "not json",
        "[]",
        json.dumps({"version": 2, "settings": {}}),
        json.dumps({"version": 1, "settings": {"language": "de"}}),
        json.dumps({"version": 1, "settings": {"keyboard_x": "left"}}),
        json.dumps({"version": 1, "settings": {"keyboard_x": 10**9}}),
        json.dumps({"version": 1, "settings": {"keyboard_x": True}}),
        "x" * 5000,
    ],
)
def test_bad_files_fall_back_to_defaults(tmp_path, content):
    path = tmp_path / "settings.json"
    path.write_text(content, encoding="utf-8")
    assert SettingsStore(path).load() == AppSettings()


def test_unknown_keys_are_ignored_and_partial_position_is_unset(tmp_path):
    path = tmp_path / "settings.json"
    path.write_text(
        json.dumps({"version": 1, "settings": {"language": "en", "future": 1, "keyboard_x": 5}}),
        encoding="utf-8",
    )
    settings = SettingsStore(path).load()
    assert settings.language == "en" and settings.keyboard_position is None
