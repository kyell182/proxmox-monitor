from fastapi import FastAPI
from fastapi.testclient import TestClient

from shared.web_files import WebFiles


def test_the_page_is_asked_again_and_the_built_files_are_not(tmp_path):
    (tmp_path / "assets").mkdir()
    (tmp_path / "index.html").write_text("<html></html>")
    (tmp_path / "assets" / "app-1a2b.js").write_text("//")
    app = FastAPI()
    app.mount("/", WebFiles(directory=tmp_path, html=True))
    client = TestClient(app)

    assert client.get("/").headers["cache-control"] == "no-cache"
    assert client.get("/tv").text == "<html></html>"
    assert "cache-control" not in client.get("/assets/app-1a2b.js").headers
