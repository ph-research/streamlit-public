LOGO_BASE = "https://a.espncdn.com/i/teamlogos"

LEAGUE_PATHS = {
    "NBA": "nba",
    "NFL": "nfl",
    "NHL": "nhl",
}

LOGO_KEYS = {
    "NBA": {
        "NOP": "no",
        "UTA": "utah",
        "GSW": "gs",
        "NYK": "ny",
        "SAS": "sa",
        "WAS": "wsh",
    },
    "NFL": {
        "WAS": "wsh",
        "LA": "lar",
    },
    "NHL": {
        "TBL": "tb",
        "SJS": "sj",
        "LAK": "la",
    },
}


def logo_url(sport: str, abbr: str) -> str:
    abbr = (abbr or "").upper()
    if not abbr:
        return ""

    league = LEAGUE_PATHS.get(sport)
    if league is None:
        return ""

    key = LOGO_KEYS.get(sport, {}).get(abbr, abbr.lower())
    return f"{LOGO_BASE}/{league}/500/{key}.png"


# Primary team colors used for UI accents. Black-primary clubs use their
# recognizable secondary (silver/ice) so the neon treatment stays legible.
TEAM_COLORS = {
    "NBA": {
        "ATL": "#E03A3E", "BOS": "#007A33", "BKN": "#C4CED4", "CHA": "#00788C",
        "CHI": "#CE1141", "CLE": "#860038", "DAL": "#00538C", "DEN": "#0E2240",
        "DET": "#C8102E", "GSW": "#1D428A", "HOU": "#CE1141", "IND": "#002D62",
        "LAC": "#C8102E", "LAL": "#552583", "MEM": "#5D76A9", "MIA": "#98002E",
        "MIL": "#00471B", "MIN": "#0C2340", "NOP": "#0C2340", "NYK": "#006BB6",
        "OKC": "#007AC1", "ORL": "#0077C0", "PHI": "#006BB6", "PHX": "#E56020",
        "POR": "#E03A3E", "SAC": "#5A2D81", "SAS": "#C4CED4", "TOR": "#CE1141",
        "UTA": "#F9A01B", "WAS": "#E31837",
    },
    "NFL": {
        "ARI": "#97233F", "ATL": "#A71930", "BAL": "#241773", "BUF": "#00338D",
        "CAR": "#0085CA", "CHI": "#E64100", "CIN": "#FB4F14", "CLE": "#FF3C00",
        "DAL": "#003594", "DEN": "#FB4F14", "DET": "#0076B6", "GB": "#FFB612",
        "HOU": "#C8102E", "IND": "#002C5F", "JAX": "#006778", "KC": "#E31837",
        "LV": "#A5ACAF", "LAC": "#0080C6", "LAR": "#003594", "LA": "#003594",
        "MIA": "#008E97", "MIN": "#4F2683", "NE": "#002244", "NO": "#D3BC8D",
        "NYG": "#0B2265", "NYJ": "#125740", "PHI": "#004C54", "PIT": "#FFB612",
        "SF": "#AA0000", "SEA": "#69BE28", "TB": "#D50A0A", "TEN": "#4B92DB",
        "WAS": "#FFB612", "WSH": "#FFB612",
    },
    "NHL": {
        "ANA": "#F47A38", "BOS": "#FFB81C", "BUF": "#003087", "CGY": "#C8102E",
        "CAR": "#CC0000", "CHI": "#CF0A2C", "COL": "#6F263D", "CBJ": "#002654",
        "DAL": "#006847", "DET": "#CE1126", "EDM": "#FF4C00", "FLA": "#C8102E",
        "LAK": "#A2AAAD", "LA": "#A2AAAD", "MIN": "#154734", "MTL": "#AF1E2D",
        "NSH": "#FFB81C", "NJD": "#CE1126", "NYI": "#00539B", "NYR": "#0038A8",
        "OTT": "#C52032", "PHI": "#F74902", "PIT": "#FCB514", "SJS": "#006D75",
        "SJ": "#006D75", "SEA": "#68A2B9", "STL": "#002F87", "TBL": "#002868",
        "TB": "#002868", "TOR": "#00205B", "UTA": "#6CACE4", "VAN": "#00205B",
        "VGK": "#B4975A", "WSH": "#C8102E", "WAS": "#C8102E", "WPG": "#AC162C",
    },
}

_FALLBACK_COLOR = "#ff9000"
_MIN_LUMA = 0.34


def _mix(color: str, other: str, weight: float) -> str:
    """Blend two #rrggbb colors; weight is the share of ``other``."""
    first = color.lstrip("#")
    second = other.lstrip("#")
    channels = [
        round(int(first[index:index + 2], 16) * (1 - weight) + int(second[index:index + 2], 16) * weight)
        for index in (0, 2, 4)
    ]
    return "#" + "".join(f"{value:02x}" for value in channels)


def team_color(sport: str, abbr: str) -> str:
    """Return a neon-safe primary accent for a team, fallback to PropHub orange."""
    base = TEAM_COLORS.get((sport or "").upper(), {}).get((abbr or "").upper())
    if not base:
        return _FALLBACK_COLOR

    red, green, blue = (int(base.lstrip("#")[index:index + 2], 16) for index in (0, 2, 4))
    luma = (0.2126 * red + 0.7152 * green + 0.0722 * blue) / 255
    if luma < _MIN_LUMA:
        base = _mix(base, "#ffffff", (_MIN_LUMA - luma) / (1 - luma))
    return base
