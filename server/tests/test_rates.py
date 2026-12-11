from proxmox.rates import RateTracker


class Clock:
    def __init__(self):
        self.now = 100.0

    def __call__(self):
        return self.now


def sample(netin, netout):
    return [{"id": "qemu/1", "netin": netin, "netout": netout}]


def test_first_sample_has_no_speed():
    tracker = RateTracker(Clock())
    assert tracker.update(sample(1000, 1000)) == {"qemu/1": (0.0, 0.0)}


def test_speed_is_growth_per_second_in_bits():
    clock = Clock()
    tracker = RateTracker(clock)
    tracker.update(sample(1000, 1000))
    clock.now += 10
    assert tracker.update(sample(2000, 3000)) == {"qemu/1": (800.0, 1600.0)}


def test_restarted_guest_shows_no_speed():
    clock = Clock()
    tracker = RateTracker(clock)
    tracker.update(sample(5000, 5000))
    clock.now += 10
    assert tracker.update(sample(10, 10)) == {"qemu/1": (0.0, 0.0)}
