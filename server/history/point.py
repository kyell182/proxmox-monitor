from sites.model import ApiModel, Site


class HistoryPoint(ApiModel):
    """One moment of a whole site. Fractions are between 0 and 1."""

    time: int
    cpu: float
    memory: float
    storage: float
    download_bits_per_second: float
    upload_bits_per_second: float
    guests_running: int


def _average(values: list[float]) -> float:
    return sum(values) / len(values) if values else 0.0


def _storage_fraction(site: Site) -> float:
    total = sum(item.total_bytes for item in site.storage)
    return sum(item.used_bytes for item in site.storage) / total if total else 0.0


def point_of(site: Site, time: int) -> HistoryPoint:
    online = [node for node in site.nodes if node.is_online]
    running = [guest for guest in site.guests if guest.status == "running"]
    return HistoryPoint(
        time=time,
        cpu=_average([node.cpu for node in online]),
        memory=_average([node.memory for node in online]),
        storage=_storage_fraction(site),
        download_bits_per_second=sum(guest.download_bits_per_second for guest in running),
        upload_bits_per_second=sum(guest.upload_bits_per_second for guest in running),
        guests_running=len(running),
    )
