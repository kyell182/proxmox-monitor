import asyncio

from fastapi.testclient import TestClient

from history.point import HistoryPoint, point_of
from history.recorder import RECORD_INTERVAL_SECONDS, HistoryRecorder
from history.store import HistoryStore
from main import create_app
from shared.settings import load_settings
from sites.demo_source import DemoSource
from sites.model import Site


def demo_site(is_online: bool = True) -> Site:
    site = asyncio.run(DemoSource().fetch())[0]
    return site.model_copy(update={"agent_online": is_online})


def point(time: int, cpu: float = 0.5) -> HistoryPoint:
    return HistoryPoint(time=time, cpu=cpu, memory=0.5, storage=0.2, download_bits_per_second=100,
                        upload_bits_per_second=50, guests_running=2)


class Clock:
    def __init__(self):
        self.now = 1_000_000.0

    def __call__(self):
        return self.now


def test_point_summarises_a_site():
    result = point_of(demo_site(), 123)
    assert result.time == 123 and result.cpu == 0.2 and result.memory == 0.5
    assert result.storage == 100 / 500 and result.download_bits_per_second == 1_000_000
    assert result.guests_running == 1


def test_store_returns_points_since_a_moment_in_order():
    store = HistoryStore(":memory:")
    for time in (100, 200, 300):
        store.add("a", point(time))
    store.add("b", point(150))
    assert [p.time for p in store.since("a", 150, 400)] == [200, 300]


def test_store_averages_long_ranges_into_blocks():
    store = HistoryStore(":memory:")
    for time in range(0, 6000, 10):
        store.add("a", point(time, cpu=time / 6000))
    points = store.since("a", 0, 6000)
    assert len(points) <= 300 and points[0].time == 0 and points[-1].cpu > points[0].cpu


def test_store_deletes_old_points():
    store = HistoryStore(":memory:")
    store.add("a", point(100))
    store.add("a", point(900))
    store.delete_before(500)
    assert [p.time for p in store.since("a", 0, 1000)] == [900]


def test_recorder_writes_one_point_per_minute():
    clock, store = Clock(), HistoryStore(":memory:")
    recorder = HistoryRecorder(store, keep_days=30, clock=clock)
    recorder.record([demo_site()])
    clock.now += RECORD_INTERVAL_SECONDS - 1
    recorder.record([demo_site()])
    clock.now += 1
    recorder.record([demo_site()])
    assert len(store.since("demo", int(clock.now) - 600, int(clock.now) + 1)) == 2


def test_recorder_skips_a_silent_site():
    store = HistoryStore(":memory:")
    HistoryRecorder(store, keep_days=30, clock=Clock()).record([demo_site(is_online=False)])
    assert store.last_time("demo") is None


def test_recorder_removes_points_past_the_keep_time():
    clock, store = Clock(), HistoryStore(":memory:")
    store.add("demo", point(1))
    HistoryRecorder(store, keep_days=1, clock=clock).record([])
    assert store.last_time("demo") is None


def test_history_route_returns_camel_case_points():
    app = create_app(load_settings({"HISTORY_DB": ":memory:"}), DemoSource())
    with TestClient(app) as client:
        app.state.history_store.add("demo", point(int(__import__("time").time()) - 60))
        response = client.get("/api/sites/demo/history?hours=24")
    body = response.json()
    assert response.status_code == 200 and body["siteId"] == "demo"
    assert body["points"][0]["downloadBitsPerSecond"] == 100


def test_history_route_refuses_an_absurd_range():
    with TestClient(create_app(load_settings({"HISTORY_DB": ":memory:"}), DemoSource())) as client:
        assert client.get("/api/sites/demo/history?hours=100000").status_code == 422
