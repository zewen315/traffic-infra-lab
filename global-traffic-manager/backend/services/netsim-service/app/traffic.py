import math
from datetime import datetime, timezone

from app.config import settings


def fraction_of_peak(hour: float, peak_hour: float, trough: float = settings.traffic_trough_fraction) -> float:
    """Smooth cosine between `trough` and 1.0, peaking at peak_hour and
    bottoming out exactly 12h later. Not a realistic double-hump curve -
    just enough to demonstrate a daily cycle without storing/drifting state."""
    return trough + (1 - trough) * (0.5 + 0.5 * math.cos(2 * math.pi * (hour - peak_hour) / 24))


def current_hour_utc() -> float:
    now = datetime.now(timezone.utc)
    return now.hour + now.minute / 60


def current_rps(peak_rps: float, peak_hour_utc: int) -> float:
    return peak_rps * fraction_of_peak(current_hour_utc(), peak_hour_utc)
