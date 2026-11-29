"""Shared sportsbook display metadata (labels + monogram badges)."""

from utils.formatting import safe_str

BOOK_LABELS = {
    "draftkings": "DraftKings",
    "fanduel": "FanDuel",
    "betmgm": "BetMGM",
    "caesars": "Caesars",
    "espnbet": "ESPN BET",
    "betrivers": "BetRivers",
    "pointsbet": "PointsBet",
    "bovada": "Bovada",
    "unibet": "Unibet",
    "williamhill": "William Hill",
    "betonline.ag": "BetOnline",
    "mybookie.ag": "MyBookie",
    "lowvig.ag": "LowVig",
    "betus": "BetUS",
}

_BOOK_BADGES = {
    "DraftKings": "DK",
    "FanDuel": "FD",
    "BetMGM": "MGM",
    "Caesars": "CZ",
    "ESPN BET": "EB",
    "BetRivers": "BR",
    "PointsBet": "PB",
    "Bovada": "BV",
    "Unibet": "UB",
    "William Hill": "WH",
    "BetOnline": "BO",
    "MyBookie": "MB",
    "LowVig": "LV",
    "BetUS": "BU",
}

_BADGE_COLORS = ("#ff9000", "#38bdf8", "#22c55e", "#a855f7", "#f472b6", "#f59e0b", "#14b8a6")


def book_label(name: str) -> str:
    key = safe_str(name).lower()
    return BOOK_LABELS.get(key, key.replace(".", " ").replace("_", " ").title())


def book_badge(label: str) -> tuple[str, str]:
    """Return (monogram, accent color) for a book display label."""
    monogram = _BOOK_BADGES.get(label)
    if not monogram:
        parts = [part for part in label.replace(".", " ").split() if part]
        monogram = (
            "".join(part[0] for part in parts[:2]).upper()
            if len(parts) > 1
            else label[:2].upper()
        )
    color = _BADGE_COLORS[sum(ord(char) for char in label) % len(_BADGE_COLORS)]
    return monogram, color
