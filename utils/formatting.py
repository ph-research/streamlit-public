import ast
import json
import math
import re
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import pandas as pd

ET = ZoneInfo("America/New_York")


def as_list(value) -> list:
    """Parse a serialized list column (literal / JSON) into a Python list."""
    if value is None:
        return []
    if isinstance(value, str):
        try:
            value = json.loads(value)
        except (ValueError, TypeError):
            try:
                value = ast.literal_eval(value)
            except (ValueError, SyntaxError):
                return []
    if isinstance(value, (list, tuple)):
        return list(value)
    try:
        return list(value)
    except TypeError:
        return []


def coerce_float(value, default=None):
    """Coerce a parquet/ndjson cell to float, mapping NaN/None to default."""
    try:
        if value is None:
            return default
        number = float(value)
        if math.isnan(number):
            return default
        return number
    except (TypeError, ValueError):
        return default


def fmt(value, digits: int = 1, default: str = "—") -> str:
    number = coerce_float(value)
    return default if number is None else f"{number:.{digits}f}"


def signed(value, digits: int = 1, suffix: str = "", default: str = "—") -> str:
    number = coerce_float(value)
    if number is None:
        return default
    return f"{number:+.{digits}f}{suffix}"


def odds(value) -> str:
    number = coerce_float(value)
    if number is None:
        return "—"
    return f"{int(number):+d}" if number > 0 else str(int(number))


def safe_str(val, default: str = "") -> str:
    if val is None:
        return default
    if isinstance(val, float) and math.isnan(val):
        return default
    text = str(val).strip()
    return default if text in ("", "nan", "None", "NaT") else text


def to_utc(value) -> pd.Timestamp | None:
    ts = pd.to_datetime(value, utc=True, errors="coerce")
    return None if pd.isna(ts) else ts


def relative_age(value, stale_after_min: int = 45) -> tuple[str, bool]:
    """Human age for a UTC ISO timestamp, e.g. ``("4m", False)``.

    Returns ``("", False)`` when the value cannot be read. Shared by the
    prediction-market cards so a stopped poll is visible instead of silently
    showing the same numbers all day.
    """
    ts = to_utc(value)
    if ts is None:
        return "", False
    minutes = (pd.Timestamp.now(tz="UTC") - ts).total_seconds() / 60
    if minutes < 0:
        minutes = 0
    label = f"{int(minutes)}m" if minutes < 60 else f"{minutes / 60:.1f}h"
    return label, minutes >= stale_after_min


def format_time_et(value) -> str:
    ts = to_utc(value)
    if ts is None:
        return "TBD"
    return ts.tz_convert(ET).strftime("%-I:%M %p ET")


def format_game_date(value) -> str:
    ts = pd.to_datetime(value, errors="coerce")
    if pd.isna(ts):
        return ""
    return ts.strftime("%a · %b %-d")


_BACKEND_VENUE_RE = re.compile(r"^[A-Z]{2,4}\d+$")


def format_venue(value) -> str:
    """Return a real venue name; hide backend placeholders such as ``HOU00``."""
    text = safe_str(value)
    if not text or text.upper() == "TBD":
        return ""
    if _BACKEND_VENUE_RE.match(text.upper()):
        return ""
    return text


def is_live(value, window_hours: int = 3) -> bool:
    ts = to_utc(value)
    if ts is None:
        return False
    now = datetime.now(timezone.utc)
    return ts <= now <= ts + timedelta(hours=window_hours)
