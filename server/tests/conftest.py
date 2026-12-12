import pytest


@pytest.fixture(autouse=True)
def in_an_empty_folder(tmp_path, monkeypatch):
    """The server keeps its data and key relative to where it runs; a test must not write into the project."""
    monkeypatch.chdir(tmp_path)
