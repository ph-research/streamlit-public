import os

try:
    import streamlit as st
except Exception:  # pragma: no cover - allows reuse outside Streamlit
    st = None


def _is_set(value) -> bool:
    """Return True when a config value is present and not a blank placeholder."""
    if value is None:
        return False
    if isinstance(value, str):
        return bool(value.strip())
    return True


def _setting(name: str, default=None):
    """Read a setting from Streamlit secrets first, then environment variables.

    Blank values are treated as unset so empty placeholders in secrets.toml
    cannot override a usable default.
    """
    if st is not None:
        try:
            if name in st.secrets:
                value = st.secrets[name]
                if _is_set(value):
                    return value
        except Exception:
            pass

    value = os.getenv(name)
    return value if _is_set(value) else default


AWS_REGION = _setting("AWS_REGION", "us-east-2")
S3_BUCKET = _setting("S3_BUCKET", "prop-bet-engine")
AWS_ACCESS_KEY_ID = _setting("AWS_ACCESS_KEY_ID")
AWS_SECRET_ACCESS_KEY = _setting("AWS_SECRET_ACCESS_KEY")
AWS_SESSION_TOKEN = _setting("AWS_SESSION_TOKEN")

SPORTS = ["NBA", "NFL", "NHL"]

SCHEDULE_EXPORT_KEYS = {
    "NBA": "data/nba/streamlit/schedule_today.parquet",
    "NFL": "data/nfl/streamlit/schedule_today.parquet",
    "NHL": "data/nhl/streamlit/schedule_today.parquet",
}

POLYMARKET_EXPORT_KEYS = {
    "NBA": "data/nba/streamlit/polymarket_embeds.ndjson",
    "NFL": "data/nfl/streamlit/polymarket_embeds.ndjson",
    "NHL": "data/nhl/streamlit/polymarket_embeds.ndjson",
}

PROP_MARKETS = {
    "NBA": [
        ("player_points", "Points"),
        ("player_rebounds", "Rebounds"),
        ("player_assists", "Assists"),
        ("player_threes", "Threes"),
        ("player_points_assists", "Pts + Ast"),
        ("player_points_rebounds", "Pts + Reb"),
        ("player_points_rebounds_assists", "Pts + Reb + Ast"),
        ("player_rebounds_assists", "Reb + Ast"),
        ("player_steals", "Steals"),
        ("player_blocks", "Blocks"),
        ("player_turnovers", "Turnovers"),
        ("player_blocks_steals", "Blk + Stl"),
        ("player_double_double", "Double-Double"),
    ],
    "NFL": [
        ("player_pass_yds", "Pass Yds"),
        ("player_rush_yds", "Rush Yds"),
        ("player_reception_yds", "Rec Yds"),
        ("player_pass_tds", "Pass TDs"),
        ("player_rush_reception_yds", "Rush + Rec Yds"),
        ("player_anytime_td", "Anytime TD"),
        ("player_receptions", "Receptions"),
        ("player_rush_attempts", "Rush Att"),
        ("player_pass_attempts", "Pass Att"),
        ("player_pass_completions", "Completions"),
        ("player_pass_interceptions", "INTs"),
    ],
    "NHL": [
        ("shots_on_goal", "Shots on Goal"),
        ("goals", "Goals"),
        ("assists", "Assists"),
        ("points", "Points"),
        ("total_saves", "Total Saves"),
    ],
}

PROP_EXPORT_KEYS = {
    sport: {
        market: f"data/{sport.lower()}/streamlit/props/{market}.ndjson"
        for market, _ in markets
    }
    for sport, markets in PROP_MARKETS.items()
}

SEARCH_EXPORT_KEYS = {
    "NBA": "data/nba/streamlit/search_index.ndjson",
    "NFL": "data/nfl/streamlit/search_index.ndjson",
    "NHL": "data/nhl/streamlit/search_index.ndjson",
}

MATCHUP_EXPORT_KEYS = {
    "NBA": "data/nba/streamlit/matchup.ndjson",
    "NFL": "data/nfl/streamlit/matchup.ndjson",
    "NHL": "data/nhl/streamlit/matchup.ndjson",
}

GAME_LINES_EXPORT_KEYS = {
    "NBA": "data/nba/streamlit/game_lines.ndjson",
    "NFL": "data/nfl/streamlit/game_lines.ndjson",
    "NHL": "data/nhl/streamlit/game_lines.ndjson",
}

# Kalshi game moneyline (prediction-market context, not a sportsbook quote).
# Only NBA is wired; other sports have no export yet.
KALSHI_GAME_EXPORT_KEYS = {
    "NBA": "data/nba/streamlit/kalshi_game.ndjson",
}

TRENDS_EXPORT_KEYS = {
    "NBA": "data/nba/streamlit/trends.ndjson",
    "NFL": "data/nfl/streamlit/trends.ndjson",
    "NHL": "data/nhl/streamlit/trends.ndjson",
}

# Player split engine (NBA and NFL; NHL added with Tier 3). One row per
# player/market/split.
SPLITS_EXPORT_KEYS = {
    "NBA": "data/nba/streamlit/splits.ndjson",
    "NFL": "data/nfl/streamlit/splits.ndjson",
    "NHL": "data/nhl/streamlit/splits.ndjson",
}

# Slate screener: one flat row per player/market on today's slate.
EXPLORE_EXPORT_KEYS = {
    "NBA": "data/nba/streamlit/explore.ndjson",
    "NFL": "data/nfl/streamlit/explore.ndjson",
    "NHL": "data/nhl/streamlit/explore.ndjson",
}

NEWS_PARSED_PREFIXES = list(
    dict.fromkeys(
        [
            _setting("NEWS_PARSED_PREFIX", "data/news/telegram/parsed"),
            "data/news/telegram/parsed",
            "data/news/parsed",
        ]
    )
)

# Telegram channels that feed each sport's News tab. Channel handles are matched
# case-insensitively against the parsed ``channel`` field.
NEWS_SPORT_CHANNELS = {
    "NBA": ("nba_injurynews", "nbainjuries"),
    "NFL": ("nfl_injury",),
    "NHL": (),
}

# LLM narration artifacts written by llm/planner.py (one JSON per run).
LLM_NARRATIVES_PREFIX = "llm/narratives"
LLM_NEWS_SPORTS = ("NBA", "NFL", "NHL")

NEWS_TZ = "America/New_York"

NBA_TZ = "America/Los_Angeles"
