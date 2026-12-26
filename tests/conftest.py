import os

import pytest

os.environ.setdefault("HUB_BACKUPS", "off")  # the backup job is tested directly, not at app start

pytest_plugins = ["nicegui.testing.user_plugin"]


@pytest.fixture(autouse=True)
def run_in_a_scratch_folder(tmp_path, monkeypatch):
    """Every test starts in its own empty folder, so the app creates a fresh database there and
    no test can touch real household data."""
    monkeypatch.chdir(tmp_path)
