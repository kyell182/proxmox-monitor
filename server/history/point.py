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
