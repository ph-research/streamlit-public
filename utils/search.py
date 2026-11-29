import json
import re
import unicodedata
from ast import literal_eval

import numpy as np
import pandas as pd
from rapidfuzz import fuzz, process

TEAM_ALIASES = {
    "NBA": {
        "ATL": "hawks",
        "BOS": "celtics celts",
        "BKN": "nets",
        "CHA": "hornets",
        "CHI": "bulls",
        "CLE": "cavs cavaliers",
        "DAL": "mavs mavericks",
        "DEN": "nuggets",
        "DET": "pistons",
        "GSW": "dubs warriors",
        "HOU": "rockets",
        "IND": "pacers",
        "LAC": "clippers",
        "LAL": "lakers",
        "MEM": "grizzlies grizz",
        "MIA": "heat",
        "MIL": "bucks",
        "MIN": "wolves timberwolves",
        "NOP": "pelicans pels",
        "NYK": "knicks",
        "OKC": "thunder",
        "ORL": "magic",
        "PHI": "sixers 76ers",
        "PHX": "suns",
        "POR": "blazers trailblazers",
        "SAC": "kings",
        "SAS": "spurs",
        "TOR": "raptors",
        "UTA": "jazz",
        "WAS": "wizards",
    },
    "NFL": {
        "ARI": "cardinals",
        "ATL": "falcons",
        "BAL": "ravens",
        "BUF": "bills",
        "CAR": "panthers",
        "CHI": "bears",
        "CIN": "bengals",
        "CLE": "browns",
        "DAL": "cowboys",
        "DEN": "broncos",
        "DET": "lions",
        "GB": "packers",
        "HOU": "texans",
        "IND": "colts",
        "JAX": "jaguars jags",
        "KC": "chiefs",
        "LV": "raiders",
        "LAC": "chargers",
        "LAR": "rams",
        "MIA": "dolphins",
        "MIN": "vikings vikes",
        "NE": "patriots pats",
        "NO": "saints",
        "NYG": "giants",
        "NYJ": "jets",
        "PHI": "eagles",
        "PIT": "steelers stillers",
        "SF": "49ers niners",
        "SEA": "seahawks hawks",
        "TB": "buccaneers bucs",
        "TEN": "titans",
        "WAS": "commanders",
    },
    "NHL": {
        "ANA": "ducks",
        "BOS": "bruins",
        "BUF": "sabres",
        "CGY": "flames",
        "CAR": "hurricanes canes",
        "CHI": "blackhawks hawks",
        "COL": "avalanche avs",
        "CBJ": "blue jackets jackets",
        "DAL": "stars",
        "DET": "red wings wings",
        "EDM": "oilers",
        "FLA": "panthers",
        "LAK": "kings",
        "MIN": "wild",
        "MTL": "canadiens habs",
        "NSH": "predators preds",
        "NJD": "devils",
        "NYI": "islanders isles",
        "NYR": "rangers",
        "OTT": "senators sens",
        "PHI": "flyers",
        "PIT": "penguins pens",
        "SJS": "sharks",
        "SEA": "kraken",
        "STL": "blues",
        "TBL": "lightning bolts",
        "TOR": "maple leafs leafs",
        "UTA": "mammoth",
        "VAN": "canucks",
        "VGK": "golden knights knights",
        "WSH": "capitals caps",
        "WPG": "jets",
    },
}

_NAME_SUFFIXES = {"jr", "sr", "ii", "iii", "iv", "v"}

_SEARCH_COLUMNS = [
    "entity_type",
    "sport",
    "entity_id",
    "name",
    "name_norm",
    "team_abbr",
    "team_name",
    "position",
    "headshot_url",
    "game_id",
    "opponent_abbr",
    "start_time_utc",
    "is_active",
    "search_terms",
    "season_source",
    "stats",
    "injury_status",
    "injury_detail",
    "injury_note",
    "injury_updated_at",
    "injury_source",
]


def normalize(value) -> str:
    """Lowercase, strip accents/punctuation, and collapse whitespace."""
    if value is None:
        return ""
    text = unicodedata.normalize("NFKD", str(value))
    text = text.encode("ascii", "ignore").decode("ascii").lower()
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def _as_list(value) -> list:
    if value is None:
        return []
    if isinstance(value, float) and pd.isna(value):
        return []
    if isinstance(value, str):
        text = value.strip()
        if not text:
            return []
        try:
            value = json.loads(text)
        except (ValueError, TypeError):
            try:
                value = literal_eval(text)
            except (ValueError, SyntaxError):
                return []
    if isinstance(value, (list, tuple)):
        return list(value)
    return []


def _acronym(name_norm: str) -> str:
    tokens = [t for t in name_norm.split() if t and t not in _NAME_SUFFIXES]
    return "".join(token[0] for token in tokens)


def _aliases_for(sport: str, team_abbr: str) -> str:
    return TEAM_ALIASES.get(str(sport).upper(), {}).get(str(team_abbr).upper(), "")


def prepare_frame(df: pd.DataFrame) -> pd.DataFrame:
    """Add normalized/token columns used by the search scorer."""
    if df is None or df.empty:
        return pd.DataFrame(columns=_SEARCH_COLUMNS)

    out = df.copy()
    for col in _SEARCH_COLUMNS:
        if col not in out.columns:
            out[col] = "" if col not in ("is_active",) else False

    for col in ("entity_type", "sport", "entity_id", "team_abbr", "opponent_abbr"):
        out[col] = out[col].fillna("").astype(str)

    out["sport"] = out["sport"].str.upper()
    out["entity_type"] = out["entity_type"].str.lower().replace("", "player")
    out["name"] = out["name"].fillna("").astype(str)
    out["team_abbr"] = out["team_abbr"].str.upper()
    out["team_name"] = out["team_name"].fillna("").astype(str)
    out["position"] = out["position"].fillna("").astype(str)
    out["headshot_url"] = out["headshot_url"].fillna("").astype(str)
    out["season_source"] = out["season_source"].fillna("none").astype(str)
    out["injury_status"] = (
        out["injury_status"].fillna("").astype(str).str.strip().str.upper()
    )
    for col in ("injury_detail", "injury_note", "injury_source"):
        out[col] = out[col].fillna("").astype(str).str.strip()

    injury_raw = out["injury_updated_at"].fillna("").astype(str).str.strip()
    injury_ts_mask = injury_raw.str.match(r"^\d{4}-\d{2}-\d{2}")
    out["injury_updated_at"] = pd.to_datetime(
        injury_raw.where(injury_ts_mask),
        utc=True,
        errors="coerce",
        format="mixed",
    )
    out["injury_updated_text"] = injury_raw
    out["game_id"] = (
        out["game_id"].fillna("").astype(str).replace({"None": "", "nan": "", "NaN": ""})
    )
    out["opponent_abbr"] = (
        out["opponent_abbr"]
        .fillna("")
        .astype(str)
        .replace({"None": "", "nan": "", "NaN": ""})
    )
    out["is_active"] = (
        out["is_active"]
        .replace({"": True, "None": True, "nan": True})
        .fillna(True)
        .astype(bool)
    )

    out["name_norm"] = out["name"].map(normalize)
    out["team_name_norm"] = out["team_name"].map(normalize)
    out["team_abbr_norm"] = out["team_abbr"].str.lower()
    out["position_norm"] = out["position"].map(normalize)

    out["stats"] = out["stats"].map(_as_list)
    out["start_time_utc"] = pd.to_datetime(
        out["start_time_utc"], utc=True, errors="coerce"
    )

    aliases = [
        _aliases_for(sport, abbr)
        for sport, abbr in zip(out["sport"], out["team_abbr"])
    ]
    out["aliases"] = aliases

    search_terms = out["search_terms"].fillna("").astype(str)
    out["search_terms_norm"] = [
        normalize(" ".join([terms, alias]))
        for terms, alias in zip(search_terms, aliases)
    ]

    out["name_tokens"] = out["name_norm"].map(lambda text: tuple(text.split()))
    out["search_tokens"] = out["search_terms_norm"].map(
        lambda text: tuple(text.split())
    )
    out["acronym"] = [
        abbr.lower() if etype == "team" else _acronym(name)
        for etype, abbr, name in zip(out["entity_type"], out["team_abbr"], out["name_norm"])
    ]
    out["fuzzy_text"] = out["name_norm"]
    team_mask = out["entity_type"] == "team"
    out.loc[team_mask, "fuzzy_text"] = (
        out.loc[team_mask, "name_norm"]
        + " "
        + out.loc[team_mask, "aliases"]
        + " "
        + out.loc[team_mask, "team_abbr_norm"]
    ).str.strip()

    return out


def _token_match(tokens_series: pd.Series, query: str, prefix: bool) -> np.ndarray:
    if prefix:
        return tokens_series.map(
            lambda tokens: any(token.startswith(query) for token in tokens)
        ).to_numpy(dtype=bool)
    return tokens_series.map(lambda tokens: query in tokens).to_numpy(dtype=bool)


def _name_score(query: str, name: str) -> float:
    q = normalize(query)
    n = normalize(name)
    if not q or not n:
        return 0.0

    tokens = n.split()
    if n == q:
        return 1000.0
    if n.startswith(q):
        return 930.0
    if q in tokens:
        return 900.0
    if any(token.startswith(q) for token in tokens):
        return 870.0
    if _acronym(n) == q:
        return 860.0

    compact_name = n.replace(" ", "")
    compact_query = q.replace(" ", "")
    if compact_name == compact_query:
        return 890.0
    if compact_name.startswith(compact_query):
        return 860.0

    if q in n:
        return 820.0

    token_scores = [
        fuzz.WRatio(q, token)
        for token in tokens
        if len(token) >= 3 and token[0] == q[0]
    ]
    fuzzy = max(token_scores, default=0.0)
    return fuzzy * 4.5 if fuzzy >= 78 else 0.0


def rank_names(query: str, names, limit: int = 5) -> list[str]:
    """Rank player names for the in-game props search."""
    q = normalize(query)
    if len(q) < 2:
        return []

    seen: set[str] = set()
    scored: list[tuple[str, float]] = []
    for name in names:
        if name is None:
            continue
        text = str(name)
        key = normalize(text)
        if not key or key in seen:
            continue
        seen.add(key)
        score = _name_score(q, text)
        if score > 0:
            scored.append((text, score))

    scored.sort(key=lambda item: (-item[1], item[0]))
    if scored:
        cutoff = max(1.0, scored[0][1] * 0.75)
        scored = [item for item in scored if item[1] >= cutoff]

    return [name for name, _ in scored[:limit]]


def search(
    index: pd.DataFrame,
    query: str,
    sport: str = "All",
    limit: int = 25,
) -> pd.DataFrame:
    """Rank players/teams by exact, prefix, token, acronym, and fuzzy match."""
    if index is None or index.empty:
        return pd.DataFrame()

    q = normalize(query)
    if len(q) < 2:
        return index.head(0).copy()

    pool = index
    if sport and sport.upper() != "ALL":
        pool = pool[pool["sport"] == sport.upper()]
    if pool.empty:
        return pool.head(0).copy()

    pool = pool.reset_index(drop=True)
    scores = np.zeros(len(pool), dtype=float)

    def boost(mask: np.ndarray, value: float) -> None:
        np.maximum(scores, mask * value, out=scores)

    name_norm = pool["name_norm"]
    is_team = (pool["entity_type"] == "team").to_numpy()
    is_player = ~is_team

    boost((name_norm == q).to_numpy(), 1000)
    boost(name_norm.str.startswith(q).to_numpy(), 930)
    boost(_token_match(pool["name_tokens"], q, prefix=False), 900)
    boost(_token_match(pool["name_tokens"], q, prefix=True), 870)
    boost(name_norm.str.contains(q, regex=False).to_numpy(), 820)
    boost((pool["acronym"] == q).to_numpy(), 860)
    boost((pool["team_abbr_norm"] == q).to_numpy(), 840)
    boost(pool["team_name_norm"].str.startswith(q).to_numpy(), 810)
    boost(pool["team_name_norm"].str.contains(q, regex=False).to_numpy(), 780)

    token_exact = _token_match(pool["search_tokens"], q, prefix=False)
    token_prefix = _token_match(pool["search_tokens"], q, prefix=True)
    boost(token_exact & is_team, 780)
    boost(token_exact & is_player, 730)
    boost(token_prefix & is_team, 720)
    boost(token_prefix & is_player, 690)
    boost(pool["search_terms_norm"].str.contains(q, regex=False).to_numpy(), 650)

    query_tokens = q.split()
    if len(query_tokens) > 1:
        def covers(tokens) -> bool:
            return all(
                any(token.startswith(query_token) for token in tokens)
                for query_token in query_tokens
            )

        boost(pool["search_tokens"].map(covers).to_numpy(dtype=bool), 805)

    prefilter = q[:2] if len(q) >= 3 else q[0]
    fuzzy_text = pool["fuzzy_text"].to_numpy()
    candidate_idx = np.flatnonzero(
        pool["fuzzy_text"].str.contains(prefilter, regex=False).to_numpy(dtype=bool)
    )
    if candidate_idx.size:
        choices = fuzzy_text[candidate_idx]
        for _, fuzzy_score, local_idx in process.extract(
            q,
            choices,
            scorer=fuzz.WRatio,
            limit=min(len(choices), 100),
            score_cutoff=75,
        ):
            idx = int(candidate_idx[local_idx])
            scores[idx] = max(scores[idx], fuzzy_score * 4.5)

    result = pool.copy()
    result["score"] = scores
    result = result[result["score"] > 0]
    if result.empty:
        return result

    result = result.sort_values(
        ["score", "entity_type", "name"],
        ascending=[False, True, True],
    )
    result = result.drop_duplicates(
        subset=["sport", "entity_type", "entity_id"],
        keep="first",
    )
    return result.head(limit).reset_index(drop=True)
