import ast
from datetime import datetime
from zoneinfo import ZoneInfo

import pandas as pd
import streamlit as st
from botocore.exceptions import ClientError

from config import (
    EXPLORE_EXPORT_KEYS,
    GAME_LINES_EXPORT_KEYS,
    KALSHI_GAME_EXPORT_KEYS,
    LLM_NARRATIVES_PREFIX,
    LLM_NEWS_SPORTS,
    MATCHUP_EXPORT_KEYS,
    NEWS_PARSED_PREFIXES,
    NEWS_TZ,
    POLYMARKET_EXPORT_KEYS,
    PROP_EXPORT_KEYS,
    SCHEDULE_EXPORT_KEYS,
    SEARCH_EXPORT_KEYS,
    SPORTS,
    SPLITS_EXPORT_KEYS,
    TRENDS_EXPORT_KEYS,
)
from data.s3_client import (
    list_keys_from_s3,
    read_json_from_s3,
    read_ndjson_from_s3,
    read_parquet_from_s3,
)
from utils.search import prepare_frame

SCHEDULE_COLUMNS = [
    "schedule_id",
    "sport",
    "season",
    "game_date",
    "start_time_utc",
    "home_team_abbr",
    "home_team_name",
    "away_team_abbr",
    "away_team_name",
    "venue_name",
    "home_team_id",
    "away_team_id",
    "away_moneyline",
    "home_moneyline",
    "away_spread",
    "home_spread",
    "away_spread_odds",
    "home_spread_odds",
    "total_line",
    "total_over_odds",
    "total_under_odds",
    "fair_total",
    "moneyline_books",
    "spread_books",
    "total_books",
    "book_count",
    "line_sources",
    "last_line_update",
    "line_source",
    "market_favorite_team",
    "market_favorite_side",
    "home_win_prob",
    "away_win_prob",
]

NUMERIC_MARKET_COLUMNS = [
    "away_moneyline",
    "home_moneyline",
    "away_spread",
    "home_spread",
    "away_spread_odds",
    "home_spread_odds",
    "total_line",
    "total_over_odds",
    "total_under_odds",
    "fair_total",
    "moneyline_books",
    "spread_books",
    "total_books",
    "book_count",
    "home_win_prob",
    "away_win_prob",
    "spread_line",
]

TEXT_COLUMNS = [
    "schedule_id",
    "sport",
    "season",
    "home_team_abbr",
    "home_team_name",
    "away_team_abbr",
    "away_team_name",
    "venue_name",
    "home_team_id",
    "away_team_id",
]


@st.cache_data(ttl=60)
def load_schedule(sport: str) -> pd.DataFrame:
    """Read a sport's Streamlit schedule export from S3."""
    key = SCHEDULE_EXPORT_KEYS.get(sport)
    if key is None:
        raise ValueError(f"No schedule export configured for {sport}")

    df = read_parquet_from_s3(key)
    return _normalize_schedule(df)


@st.cache_data(ttl=60)
def load_polymarket_embeds(sport: str) -> pd.DataFrame:
    """Read a sport's Polymarket embed export from S3."""
    key = POLYMARKET_EXPORT_KEYS.get(sport)
    if key is None:
        raise ValueError(f"No Polymarket export configured for {sport}")

    # schedule_id can contain leading zeros (e.g. NBA "0022600006").
    df = read_ndjson_from_s3(key, dtype={"schedule_id": str})
    if df.empty:
        return df

    if "schedule_id" in df.columns:
        df["schedule_id"] = df["schedule_id"].astype(str)

    return df


@st.cache_data(ttl=60)
def load_matchup(sport: str) -> pd.DataFrame:
    """Read a sport's Streamlit matchup export from S3."""
    key = MATCHUP_EXPORT_KEYS.get(sport)
    if key is None:
        raise ValueError(f"No matchup export configured for {sport}")

    df = read_ndjson_from_s3(key, dtype={"game_id": str})
    if df.empty:
        return df

    if "game_id" in df.columns:
        df["game_id"] = df["game_id"].astype(str)

    for col in NUMERIC_MARKET_COLUMNS:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    return df


@st.cache_data(ttl=60)
def load_game_lines(sport: str) -> pd.DataFrame:
    """Read a sport's per-book game-lines export from S3."""
    key = GAME_LINES_EXPORT_KEYS.get(sport)
    if key is None:
        return pd.DataFrame()

    try:
        df = read_ndjson_from_s3(
            key,
            dtype={"home_team_abbr": str, "away_team_abbr": str},
        )
    except ClientError as exc:
        code = exc.response.get("Error", {}).get("Code", "")
        if code in ("NoSuchKey", "404", "NotFound"):
            return pd.DataFrame()
        raise

    if df.empty:
        return df

    if "game_date" in df.columns:
        df["game_date"] = pd.to_datetime(df["game_date"], errors="coerce")

    for col in ("home_team_abbr", "away_team_abbr"):
        if col in df.columns:
            df[col] = df[col].fillna("").astype(str)

    return df


KALSHI_GAME_NUMERIC = (
    "away_win_prob",
    "home_win_prob",
    "away_win_prob_norm",
    "home_win_prob_norm",
    "implied_total",
    "volume",
)


@st.cache_data(ttl=60)
def load_kalshi_game(sport: str) -> pd.DataFrame:
    """Read a sport's Kalshi game-moneyline export from S3.

    Prediction-market context only: these probabilities never feed the book
    odds or the slate moneyline.
    """
    key = KALSHI_GAME_EXPORT_KEYS.get(sport)
    if key is None:
        return pd.DataFrame()

    try:
        df = read_ndjson_from_s3(
            key,
            dtype={"schedule_id": str, "home_team_abbr": str, "away_team_abbr": str},
        )
    except ClientError as exc:
        code = exc.response.get("Error", {}).get("Code", "")
        if code in ("NoSuchKey", "404", "NotFound"):
            return pd.DataFrame()
        raise

    if df.empty:
        return df

    df["schedule_id"] = df["schedule_id"].astype(str)
    for col in KALSHI_GAME_NUMERIC:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    return df


@st.cache_data(ttl=60)
def load_props(sport: str, market: str) -> pd.DataFrame:
    """Read one market's Streamlit prop export from S3."""
    key = PROP_EXPORT_KEYS.get(sport, {}).get(market)
    if key is None:
        raise ValueError(f"No prop export configured for {sport}/{market}")

    try:
        df = read_ndjson_from_s3(key, dtype={"game_id": str, "player_id": str})
    except ClientError as exc:
        code = exc.response.get("Error", {}).get("Code", "")
        if code in ("NoSuchKey", "404", "NotFound"):
            return pd.DataFrame()
        raise

    if df.empty:
        return df

    for col in ("game_id", "player_id"):
        if col in df.columns:
            df[col] = df[col].astype(str)

    return df


@st.cache_data(ttl=60)
def load_trends(sport: str) -> pd.DataFrame:
    """Read a sport's Streamlit trends export from S3."""
    key = TRENDS_EXPORT_KEYS.get(sport)
    if key is None:
        raise ValueError(f"No trends export configured for {sport}")

    df = read_ndjson_from_s3(key, dtype={"game_id": str, "player_id": str})
    if df.empty:
        return df

    for col in ("game_id", "player_id"):
        if col in df.columns:
            df[col] = df[col].fillna("").astype(str)

    for col in (
        "line",
        "line_open",
        "line_move",
        "season_avg",
        "l5_avg",
        "l10_avg",
        "form_z",
        "trend",
        "season_std",
        "over_rate",
        "under_rate",
        "market_over_prob",
        "edge_pp",
        "shrunk_edge_pp",
        "wilson_lb",
        "roi",
        "n_graded",
        "over_hits",
        "under_hits",
        "pushes",
    ):
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    return df


@st.cache_data(ttl=60)
def load_splits(sport: str) -> pd.DataFrame:
    """Read a sport's player split export from S3.

    Returns an empty frame when the sport has no split export yet, so the
    prop card can call this unconditionally.
    """
    key = SPLITS_EXPORT_KEYS.get(sport)
    if key is None:
        return pd.DataFrame()

    try:
        df = read_ndjson_from_s3(key, dtype={"player_id": str})
    except ClientError as exc:
        code = exc.response.get("Error", {}).get("Code", "")
        if code in ("NoSuchKey", "404", "NotFound"):
            return pd.DataFrame()
        raise

    if df.empty:
        return df

    if "player_id" in df.columns:
        df["player_id"] = df["player_id"].astype(str)

    for col in (
        "split_order",
        "n_games",
        "avg_value",
        "median_value",
        "low_value",
        "high_value",
    ):
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    return df


@st.cache_data(ttl=60)
def load_explore(sport: str) -> pd.DataFrame:
    """Read a sport's slate screener export from S3.

    One row per player/market. Returns an empty frame when the sport has no
    screener export yet.
    """
    key = EXPLORE_EXPORT_KEYS.get(sport)
    if key is None:
        return pd.DataFrame()

    try:
        df = read_ndjson_from_s3(key, dtype={"player_id": str, "game_id": str})
    except ClientError as exc:
        code = exc.response.get("Error", {}).get("Code", "")
        if code in ("NoSuchKey", "404", "NotFound"):
            return pd.DataFrame()
        raise

    if df.empty:
        return df

    for col in ("player_id", "game_id"):
        if col in df.columns:
            df[col] = df[col].astype(str)

    for col in (
        "line",
        "over_best_line",
        "over_best_odds",
        "under_best_line",
        "under_best_odds",
        "total_books",
        "book_over_prob",
        "book_under_prob",
        "season_avg",
        "l5_avg",
        "l10_avg",
        "trend",
        "season_std",
        "median_value",
        "p10_value",
        "p90_value",
        "avg_margin",
        "value_mean",
        "value_std",
        "per36",
        "per100",
        "usage_pct",
        "n_season",
        "over_season",
        "over_hits_season",
        "decided_season",
        "hit_rate",
        "hit_rate_l20",
        "over_hits_l20",
        "decided_l20",
        "decided_l5",
        "decided_l10",
        "empirical_over_prob",
        "normal_over_prob",
        "n_l5",
        "over_l5",
        "n_l10",
        "over_l10",
        "hit_rate_l5",
        "hit_rate_l10",
        "form_z",
        "line_gap_z",
        "min_l5",
        "min_l10",
        "min_season",
        "min_std_l10",
        "minutes_for_line",
        "dvp_rank",
        "dvp_teams",
        "dvp_allowed_pg",
        "dvp_allowed_l5",
        "game_spread",
        "game_total",
        "proj_possessions",
        "model_total",
        "total_edge",
        "kalshi_edge_over",
        "kalshi_edge_under",
        # NFL context columns
        "snap_pg",
        "snap_pct_pg",
        "snap_pct_l5",
        "snap_pct_l10",
        "snap_pct_std_l10",
        "snaps_for_line",
        "opps_for_line",
        "stat_per_snap",
        "stat_per_opp",
        "exp_td_pg",
        "actual_tds",
        "td_prob",
        "rz_touches_pg",
        "rz_share",
        "inside10_touches_pg",
        "gl_touches",
        "separation",
        "cushion",
        "air_yards_share",
        "yac_above_exp",
        "cov_yds_per_target",
        "cov_passer_rating",
        "cov_targets_pg",
        "cov_rank",
        "blitz_rate",
        "avg_pass_rushers",
        "avg_defense_box",
        "heavy_box_rate",
        "team_implied",
    ):
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    return df


@st.cache_data(ttl=300)
def load_search_index(sport: str) -> pd.DataFrame:
    """Read a sport's Streamlit search index from S3."""
    key = SEARCH_EXPORT_KEYS.get(sport)
    if key is None:
        raise ValueError(f"No search export configured for {sport}")

    df = read_ndjson_from_s3(
        key,
        dtype={
            "entity_id": str,
            "game_id": str,
            "team_abbr": str,
            "opponent_abbr": str,
        },
    )
    if df.empty:
        return df

    for col in ("entity_id", "game_id", "team_abbr", "opponent_abbr", "sport"):
        if col in df.columns:
            df[col] = (
                df[col]
                .fillna("")
                .astype(str)
                .replace({"None": "", "nan": "", "NaN": ""})
            )

    return df


@st.cache_data(ttl=300)
def load_all_search_index() -> pd.DataFrame:
    """Load every sport's search index and precompute match columns once."""
    frames: list[pd.DataFrame] = []
    errors: dict[str, str] = {}

    for sport in SPORTS:
        try:
            df = load_search_index(sport)
        except Exception as exc:
            errors[sport] = str(exc)
            continue

        if df is not None and not df.empty:
            frames.append(df)

    if not frames:
        if errors:
            detail = "; ".join(f"{sport}: {msg}" for sport, msg in errors.items())
            raise RuntimeError(f"Search index could not be loaded ({detail})")
        return pd.DataFrame()

    combined = pd.concat(frames, ignore_index=True)
    combined = prepare_frame(combined)
    combined = combined.drop_duplicates(
        subset=["sport", "entity_type", "entity_id"],
        keep="first",
    ).reset_index(drop=True)
    combined.attrs["errors"] = errors
    return combined


@st.cache_data(ttl=60)
def load_news_today() -> pd.DataFrame:
    """Read today's parsed Telegram news (ET); resets at midnight."""
    day = datetime.now(ZoneInfo(NEWS_TZ)).date()

    try:
        df = _read_news_day(day)
    except Exception as exc:
        raise RuntimeError(f"News read failed for {day}: {exc}") from exc

    if df is None or df.empty:
        return pd.DataFrame()

    df = df.copy()
    df["file_date"] = day.isoformat()
    return _normalize_news(df)


def _read_news_day(day) -> pd.DataFrame:
    """Return the first existing parsed file for a day, or an empty frame."""
    for prefix in NEWS_PARSED_PREFIXES:
        key = f"{prefix}/{day.isoformat()}.ndjson"
        try:
            return read_ndjson_from_s3(key)
        except ClientError as exc:
            code = exc.response.get("Error", {}).get("Code", "")
            if code in ("NoSuchKey", "404", "NotFound"):
                continue
            raise
    return pd.DataFrame()


def _first_category(value) -> str:
    if isinstance(value, str):
        try:
            value = ast.literal_eval(value)
        except (ValueError, SyntaxError):
            value = []
    if isinstance(value, (list, tuple)) and value:
        return str(value[0])
    return "news"


def _normalize_news(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    for col in ("message_datetime_utc", "edit_datetime_utc"):
        if col not in df.columns:
            df[col] = ""
    for col in ("text", "channel", "channel_name", "injury_status"):
        if col in df.columns:
            df[col] = df[col].fillna("").astype(str)

    if "categories" in df.columns:
        df["event_type"] = df["categories"].apply(_first_category)
    else:
        df["event_type"] = "news"

    df["message_ts"] = df["message_datetime_utc"]
    df["edit_ts"] = df["edit_datetime_utc"]
    df["sort_ts"] = pd.to_datetime(df["message_ts"], utc=True, errors="coerce")

    return df.sort_values("sort_ts", ascending=False, na_position="last").reset_index(
        drop=True
    )


@st.cache_data(ttl=60)
def load_llm_news_today(sport: str) -> pd.DataFrame:
    """Read today's LLM narration artifacts for a sport (ET day).

    Artifacts live at ``llm/narratives/<sport>/<date>/<edition>/<run_key>.json``
    and are written by the narration service after each Discord post.
    """
    if sport.upper() not in LLM_NEWS_SPORTS:
        return pd.DataFrame()

    day = datetime.now(ZoneInfo(NEWS_TZ)).date().isoformat()
    prefix = f"{LLM_NARRATIVES_PREFIX}/{sport.lower()}/{day}/"

    try:
        keys = list_keys_from_s3(prefix)
    except Exception as exc:
        raise RuntimeError(f"LLM narrative list failed for {prefix}: {exc}") from exc

    rows: list[dict] = []
    for entry in keys:
        key = entry["key"]
        if not key.endswith(".json") or key.endswith("/latest.json"):
            continue
        try:
            artifact = read_json_from_s3(key)
        except Exception:
            continue
        if not isinstance(artifact, dict):
            continue
        if str(artifact.get("sport") or "").lower() != sport.lower():
            continue

        # ``text`` is the exact content posted to Discord; strip its subtext
        # marker so the card renders it as a normal line.
        message = str(artifact.get("text") or artifact.get("message") or "")
        message = message.replace("\n-# ", "\n").strip()
        if not message:
            continue

        generated = artifact.get("generated_at") or ""
        rows.append(
            {
                "content_hash": artifact.get("run_key") or key,
                "message_id": artifact.get("run_key") or key,
                "channel": "ai",
                "channel_name": "PropHub AI",
                "message_datetime_utc": generated,
                "edit_datetime_utc": "",
                "categories": ["AI"],
                "injury_status": "",
                "body_parts": [],
                "has_media": False,
                "media_type": None,
                "views": None,
                "forwards": None,
                "text": message,
                "event_type": "AI",
                "is_ai": True,
            }
        )

    if not rows:
        return pd.DataFrame()

    df = pd.DataFrame(rows)
    df = df.drop_duplicates(subset=["content_hash"]).reset_index(drop=True)
    df["message_ts"] = df["message_datetime_utc"]
    df["edit_ts"] = df["edit_datetime_utc"]
    df["sort_ts"] = pd.to_datetime(df["message_ts"], utc=True, errors="coerce")
    return df.sort_values("sort_ts", ascending=False, na_position="last").reset_index(
        drop=True
    )


def _normalize_schedule(df: pd.DataFrame) -> pd.DataFrame:
    if df is None or df.empty:
        return pd.DataFrame(columns=SCHEDULE_COLUMNS)

    df = df.copy()

    for col in TEXT_COLUMNS:
        if col in df.columns:
            df[col] = df[col].fillna("").astype(str)

    df["game_date"] = pd.to_datetime(df["game_date"], errors="coerce")
    df["start_time_utc"] = pd.to_datetime(
        df["start_time_utc"], utc=True, errors="coerce"
    )

    for col in NUMERIC_MARKET_COLUMNS:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    return df.sort_values("start_time_utc").reset_index(drop=True)
