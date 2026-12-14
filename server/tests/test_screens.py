import asyncio
import re
from pathlib import Path
from typing import get_args

import pytest
from fastapi.testclient import TestClient

from auth.dependencies import current_user
from auth.user import SessionUser
from main import create_app
from screens.model import Palette, ScreenInput
from screens.store import ScreenStore
from shared.database import Database
from shared.secret_cipher import SecretCipher
from shared.tokens import hash_token
from shared.settings import load_settings
from sites.demo_source import DemoSource

WANTED = {"name": "Gang", "panels": ["attention", "map"], "siteIds": [], "rotateSeconds": 20}


@pytest.fixture
def app(tmp_path):
    env = {"SOURCE": "demo", "DATA_DIR": str(tmp_path), "ENCRYPTION_KEY_FILE": str(tmp_path / "secret.key")}
    return create_app(load_settings(env))


def linked_screen(client, **changes):
    screen = client.post("/api/settings/screens", json={**WANTED, **changes}).json()
    token = client.post(f"/api/settings/screens/{screen['id']}/link").json()["token"]
    return screen["id"], {"Authorization": f"Bearer {token}"}


def test_a_screen_reads_its_data_with_its_link_and_no_login(app):
    client = TestClient(app)
    _, headers = linked_screen(client)
    asyncio.run(app.state.snapshot.refresh())
    app.dependency_overrides[current_user] = lambda: (_ for _ in ()).throw(AssertionError("no login for a screen"))
    body = client.get("/api/screen", headers=headers).json()
    assert body["screen"]["name"] == "Gang" and [site["id"] for site in body["sites"]] == ["demo"]


def test_a_screen_only_sees_its_own_locations(app):
    client = TestClient(app)
    _, headers = linked_screen(client, siteIds=["elsewhere"])
    asyncio.run(app.state.snapshot.refresh())
    assert client.get("/api/screen", headers=headers).json()["sites"] == []
    assert client.get("/api/screen/history/demo", headers=headers).status_code == 404
    assert client.get("/api/screen/history/demo/lines?subject=lxc/100", headers=headers).status_code == 404


def test_without_a_valid_link_there_is_nothing(app):
    client = TestClient(app)
    assert client.get("/api/screen").status_code == 401
    assert client.get("/api/screen", headers={"Authorization": "Bearer wrong"}).status_code == 401


def test_a_new_link_or_removing_the_screen_stops_the_old_link(app):
    client = TestClient(app)
    screen_id, old = linked_screen(client)
    client.post(f"/api/settings/screens/{screen_id}/link")
    assert client.get("/api/screen", headers=old).status_code == 401
    assert client.delete(f"/api/settings/screens/{screen_id}").status_code == 204
    assert client.get("/api/settings/screens").json() == []


def test_changing_a_screen_keeps_its_link(app):
    client = TestClient(app)
    screen_id, headers = linked_screen(client)
    assert client.put(f"/api/settings/screens/{screen_id}", json={**WANTED, "name": "Lokaal"}).status_code == 200
    assert client.get("/api/screen", headers=headers).json()["screen"]["name"] == "Lokaal"


def test_an_admin_can_copy_the_link_again(app):
    client = TestClient(app)
    screen_id, headers = linked_screen(client)
    token = client.get(f"/api/settings/screens/{screen_id}/link").json()["token"]
    assert headers["Authorization"] == f"Bearer {token}"
    assert client.get("/api/settings/screens").json()[0]["canCopyLink"] is True
    app.dependency_overrides[current_user] = lambda: SessionUser(username="v", name="V", role="viewer")
    assert client.get(f"/api/settings/screens/{screen_id}/link").status_code == 403


def test_a_link_from_before_keeps_working_but_cannot_be_copied(tmp_path):
    database = Database(tmp_path / "old.db")
    config = ScreenInput(name="Gang", panels=["attention"]).model_dump_json()
    with database.connect() as connection:
        connection.execute("CREATE TABLE screens (id TEXT PRIMARY KEY, config TEXT NOT NULL, token_hash TEXT UNIQUE)")
        connection.execute("INSERT INTO screens VALUES ('a', ?, ?)", (config, hash_token("old")))
    store = ScreenStore(database, SecretCipher("k" * 40))
    assert store.by_token("old").name == "Gang" and store.current_link("a") is None
    assert store.all()[0].can_copy_link is False


def test_a_screen_keeps_how_far_back_its_graphs_go(app):
    client = TestClient(app)
    _, headers = linked_screen(client, historyPeriod="week")
    assert client.get("/api/screen", headers=headers).json()["screen"]["historyPeriod"] == "week"
    assert client.post("/api/settings/screens", json={**WANTED, "historyPeriod": "decade"}).status_code == 422


BLOCK = {"id": "a", "kind": "guests", "x": 0, "y": 0, "w": 6, "h": 4, "siteId": "elsewhere", "guestTags": ["klas3"]}


def test_an_arranged_screen_reads_only_the_locations_of_its_blocks(app):
    client = TestClient(app)
    asyncio.run(app.state.snapshot.refresh())
    _, headers = linked_screen(client, panels=[], pages=[{"blocks": [BLOCK]}])
    assert client.get("/api/screen", headers=headers).json()["sites"] == []
    _, headers = linked_screen(client, pages=[{"blocks": [{**BLOCK, "siteId": "demo"}]}])
    body = client.get("/api/screen", headers=headers).json()
    assert [site["id"] for site in body["sites"]] == ["demo"]
    assert body["screen"]["pages"][0]["blocks"][0]["guestTags"] == ["klas3"]


def test_a_block_outside_the_grid_is_refused(app):
    pages = [{"blocks": [{**BLOCK, "x": 8}]}]
    assert TestClient(app).post("/api/settings/screens", json={**WANTED, "pages": pages}).status_code == 422
    assert TestClient(app).post("/api/settings/screens", json={**WANTED, "panels": []}).status_code == 422


def test_a_screen_keeps_where_the_boxes_of_its_map_were_put(app):
    client = TestClient(app)
    positions = {"guest:lxc/100": {"x": 40, "y": -20}}
    pages = [{"blocks": [{**BLOCK, "kind": "map", "siteId": "demo", "positions": positions}]}]
    _, headers = linked_screen(client, pages=pages)
    assert client.get("/api/screen", headers=headers).json()["screen"]["pages"][0]["blocks"][0]["positions"] == positions


def test_a_viewer_cannot_make_screen_links(app):
    app.dependency_overrides[current_user] = lambda: SessionUser(username="v", name="V", role="viewer")
    assert TestClient(app).post("/api/settings/screens", json=WANTED).status_code == 403


def test_every_colour_theme_of_the_page_can_be_chosen_for_a_screen():
    page = (Path(__file__).parents[2] / "web" / "src" / "shell" / "palettes.ts").read_text(encoding="utf-8")
    assert re.findall(r"key: '([a-z-]+)'", page) == list(get_args(Palette))


def test_a_layout_from_the_coarse_grid_moves_to_the_fine_one():
    block = {"id": "a", "kind": "clock", "x": 6, "y": 4, "w": 6, "h": 4, "scale": 100}
    saved = ScreenInput.model_validate({"name": "Gang", "pages": [{"blocks": [block]}]})
    moved = saved.pages[0].blocks[0]
    assert (moved.x, moved.y, moved.w, moved.h, moved.scale) == (48, 24, 48, 24, 0)
    assert ScreenInput.model_validate_json(saved.model_dump_json(by_alias=True)) == saved
