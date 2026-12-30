"""The points of the graphs, for a whole site and for single lines."""
from sites.model import ApiModel

TIMEFRAMES = ("hour", "day", "week", "month", "year")


class HistoryPoint(ApiModel):
    """One moment of a whole site. Fractions are between 0 and 1."""

    time: int
    cpu: float
    memory: float
    storage: float
    download_bits_per_second: float
    upload_bits_per_second: float
    # None from an older agent, which does not send these.
    io_wait: float | None = None
    swap: float | None = None


class LinePoint(ApiModel):
    """One moment of one server, guest or storage. A figure it does not have stays None."""

    time: int
    cpu: float | None = None
    memory: float | None = None
    storage: float | None = None
    download_bits_per_second: float | None = None
    upload_bits_per_second: float | None = None
