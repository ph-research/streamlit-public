import html
import socket

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

from components import nav
from components.game_odds_card import render_game_odds_card
from components.kalshi_game_card import render_kalshi_game_card
from components.matchup_card import render_matchup_card
from components.prop_card import render_prop_card
from components.prop_filters import render_prop_filters
from config import PROP_MARKETS
from data.loaders import (
    load_game_lines,
    load_matchup,
    load_polymarket_embeds,
    load_props,
    load_schedule,
)
from utils.errors import log_exception
from utils.formatting import (
    as_list,
    format_game_date,
    format_time_et,
    format_venue,
    is_live,
    safe_str,
)
from utils.search import normalize, rank_names
from utils.theme import ACCENT, inject_theme


@st.cache_data(ttl=60)
def _embed_host_blocked() -> bool:
    """Detect a DNS sinkhole such as 0.0.0.0 embed.polymarket.com."""
    try:
        infos = socket.getaddrinfo("embed.polymarket.com", 443)
    except OSError:
        return True

    ips = {info[4][0] for info in infos}
    return not ips or ips.issubset({"0.0.0.0", "127.0.0.1", "::1", "::"})


def _load_game_props(sport: str, schedule_id: str) -> pd.DataFrame:
    """Concatenate every prop market for one game."""
    frames: list[pd.DataFrame] = []

    for market, label in PROP_MARKETS.get(sport, []):
        try:
            df = load_props(sport, market)
        except Exception:
            continue

        if df is None or df.empty or "game_id" not in df.columns:
            continue

        game_df = df[df["game_id"].astype(str) == schedule_id].copy()
        if game_df.empty or "player_name" not in game_df.columns:
            continue

        game_df["market"] = market
        game_df["market_label"] = label
        game_df["player_name_norm"] = game_df["player_name"].fillna("").map(normalize)
        frames.append(game_df)

    if not frames:
        return pd.DataFrame()

    return pd.concat(frames, ignore_index=True)


def _season_summary(rows: pd.DataFrame, sport: str) -> str:
    bits: list[str] = []
    for market, label in PROP_MARKETS.get(sport, []):
        market_rows = rows[rows["market"] == market]
        if market_rows.empty:
            continue

        avg = pd.to_numeric(market_rows.iloc[0].get("season_avg"), errors="coerce")
        if pd.notna(avg):
            bits.append(f"{label} {float(avg):.1f}")

    return " · ".join(bits)


def _render_prop_search(
    sport: str,
    schedule_id: str,
    query: str,
    teams: list[str],
) -> None:
    props = _load_game_props(sport, schedule_id)
    if props.empty:
        st.info("No props have been published for this game yet.")
        return

    team_keys = {safe_str(team).upper() for team in teams if safe_str(team)}
    if "team_abbr" in props.columns:
        props = props[props["team_abbr"].map(safe_str).str.upper().isin(team_keys)]
    else:
        props = props.iloc[0:0]

    if props.empty:
        st.info("No props have been published for this game's teams yet.")
        return

    name_map: dict[str, str] = {}
    for player_name in props["player_name"].dropna().astype(str):
        name_map.setdefault(normalize(player_name), player_name)

    matches = rank_names(query, list(name_map.values()), limit=5)
    if not matches:
        st.info(f'No players on this game matched "{safe_str(query)}".')
        return

    for name in matches:
        rows = props[props["player_name_norm"] == normalize(name)]
        if rows.empty:
            continue

        first = rows.iloc[0]
        team = safe_str(first.get("team_abbr"))
        opponent = safe_str(first.get("opponent_abbr"))
        position = safe_str(first.get("position")).upper()
        meta = " · ".join(
            part
            for part in (
                team,
                f"vs {opponent}" if opponent else "",
                position,
            )
            if part
        )
        season = _season_summary(rows, sport)

        season_html = (
            '<div style="font-size:9px;color:#9090a8;font-family:\'DM Mono\',monospace;'
            'letter-spacing:0.03em;margin-top:3px;">'
            "Season · " + html.escape(season) + "</div>"
            if season
            else ""
        )

        st.markdown(
            '<div style="background:#0d0d14;border:1px solid #ffffff0f;'
            'border-left:2px solid #ff9000;border-radius:8px;'
            'padding:9px 11px;margin:10px 0 6px;">'
            '<div style="display:flex;align-items:baseline;justify-content:space-between;gap:8px;">'
            f'<span style="font-size:14px;font-weight:700;color:#f0f0f5;">'
            f"{html.escape(name)}</span>"
            '<span style="font-size:9px;color:#9090a8;font-family:\'DM Mono\',monospace;'
            f'letter-spacing:0.04em;text-align:right;">{html.escape(meta)}</span>'
            "</div>"
            + season_html
            + "</div>",
            unsafe_allow_html=True,
        )

        for market, label in PROP_MARKETS.get(sport, []):
            market_rows = rows[rows["market"] == market]
            if market_rows.empty:
                continue

            st.markdown(
                '<div style="font-family:\'DM Mono\',monospace;font-size:9px;color:#ff9000;'
                'letter-spacing:0.08em;text-transform:uppercase;margin:2px 0 5px;">'
                f"{html.escape(label)}</div>",
                unsafe_allow_html=True,
            )
            for _, row in market_rows.sort_values("line", ascending=False).iterrows():
                render_prop_card(row)


def _render_props(sport: str, schedule_id: str, teams: list[str]) -> None:
    markets = PROP_MARKETS.get(sport, [])
    if not markets:
        st.info(f"No prop markets configured for {sport} yet.")
        return

    query = st.text_input(
        "Search players in this game",
        key=f"prop_search_{sport}_{schedule_id}",
        placeholder="Search a player to see all markets and stats…",
        label_visibility="collapsed",
    )
    normalized_query = normalize(query)
    if normalized_query:
        if len(normalized_query) < 2:
            st.caption("Type at least 2 characters to search players.")
            return
        _render_prop_search(sport, schedule_id, query, teams)
        return

    labels = [label for _, label in markets]
    key_by_label = {label: market for market, label in markets}

    choice = st.segmented_control(
        "market_selector",
        options=labels,
        default=labels[0],
        label_visibility="collapsed",
        key=f"prop_market_{sport}_{schedule_id}",
    )
    if choice is None:
        choice = labels[0]

    market = key_by_label[choice]

    try:
        df = load_props(sport, market)
    except Exception:
        log_exception(f"Could not load the {sport}/{market} prop export")
        st.error(f"Could not load the {choice} prop export.")
        return

    if df.empty:
        st.info(f"No {choice} props have been published for today yet.")
        return

    if "game_id" not in df.columns:
        st.warning("Prop export is missing the game_id column.")
        return

    game_df = df[df["game_id"].astype(str) == schedule_id].copy()
    if game_df.empty:
        st.info(f"No {choice} props for this game yet.")
        return

    team_keys = {safe_str(team).upper() for team in teams if safe_str(team)}
    if "team_abbr" in game_df.columns:
        game_df = game_df[
            game_df["team_abbr"].map(safe_str).str.upper().isin(team_keys)
        ].copy()
    else:
        game_df = game_df.iloc[0:0]

    if game_df.empty:
        st.info(f"No {choice} props for this game's teams yet.")
        return

    view = render_prop_filters(game_df, sport, schedule_id, teams)

    st.markdown(
        '<div style="font-family:\'DM Mono\',monospace;font-size:9px;color:#56566a;'
        'letter-spacing:0.07em;text-transform:uppercase;margin:2px 0 10px;">'
        f"{len(view)} of {len(game_df)} players · best lines · books · recent form · Kalshi/Polymarket leans"
        "</div>",
        unsafe_allow_html=True,
    )

    if view.empty:
        st.info("No players match these filters.")
        return

    for _, row in view.iterrows():
        render_prop_card(row)


def _render_matchup(sport: str, schedule_id: str, market_row=None):
    try:
        df = load_matchup(sport)
    except Exception:
        log_exception(f"Could not load the {sport} matchup export")
        st.error("Could not load the matchup export.")
        return None

    if df.empty:
        st.info("No matchup data has been published for today yet.")
        return None

    if "game_id" not in df.columns:
        st.warning("Matchup export is missing the game_id column.")
        return None

    match = df[df["game_id"].astype(str) == schedule_id]
    if match.empty:
        st.info("No matchup data for this game yet.")
        return None

    row = match.iloc[0]
    render_matchup_card(row, sport, market_row=market_row)
    return row


def _game_lines_for(sport: str, game) -> list:
    try:
        df = load_game_lines(sport)
    except Exception:
        return []

    if df.empty or "game_lines" not in df.columns:
        return []

    game_date = pd.to_datetime(game.get("game_date"), errors="coerce")
    if pd.isna(game_date):
        return []

    home = safe_str(game.get("home_team_abbr")).upper()
    away = safe_str(game.get("away_team_abbr")).upper()

    for _, row in df.iterrows():
        row_date = pd.to_datetime(row.get("game_date"), errors="coerce")
        if pd.isna(row_date) or row_date.date() != game_date.date():
            continue
        if safe_str(row.get("home_team_abbr")).upper() != home:
            continue
        if safe_str(row.get("away_team_abbr")).upper() != away:
            continue
        return as_list(row.get("game_lines"))

    return []


def _render_polymarket(sport: str, schedule_id: str) -> None:
    try:
        embeds = load_polymarket_embeds(sport)
    except Exception:
        log_exception(f"Could not load the {sport} Polymarket embed export")
        st.error("Could not load the Polymarket embed export.")
        return

    if embeds.empty:
        st.info("No Polymarket embed has been published for today's slate yet.")
        return

    if "schedule_id" not in embeds.columns:
        st.warning("Polymarket export is missing the schedule_id column.")
        return

    match = embeds[embeds["schedule_id"].astype(str) == schedule_id]
    if match.empty:
        st.info("Polymarket has not listed this game yet.")
        return

    embed = match.iloc[0]
    url = safe_str(embed.get("embed_url"))
    valid = embed.get("valid")

    if not url:
        st.info("No Polymarket embed URL for this game.")
        return

    if not pd.isna(valid) and not bool(valid):
        st.info("Polymarket has not listed this game yet.")
        return

    if _embed_host_blocked():
        st.warning(
            "Polymarket's embed host is blocked by DNS on this machine "
            "(embed.polymarket.com resolves to 0.0.0.0). "
            "Whitelist embed.polymarket.com in your DNS filter or hosts file, "
            "then reload."
        )
        st.code(url, language="text")
        return

    components.iframe(url, height=310, scrolling=False)

    slug = safe_str(embed.get("polymarket_slug"))
    if slug:
        st.caption(f"Polymarket event: {slug}")


def render() -> None:
    inject_theme()
    nav.render(active="slate", with_back=True)

    sport = st.session_state.get("selected_sport", "NBA")
    schedule_id = str(st.session_state.get("selected_game", ""))

    try:
        df = load_schedule(sport)
    except Exception:
        log_exception(f"Could not load the {sport} schedule export")
        st.error(f"Could not load the {sport} schedule export.")
        return

    match = df[df["schedule_id"].astype(str) == schedule_id]
    if match.empty:
        st.warning("That game is no longer on today's slate.")
        return

    game = match.iloc[0]
    away_key = safe_str(game.get("away_team_abbr"), "AWY")
    home_key = safe_str(game.get("home_team_abbr"), "HME")
    away_name = safe_str(game.get("away_team_name"), "")
    home_name = safe_str(game.get("home_team_name"), "")
    venue = format_venue(game.get("venue_name"))
    game_time = format_time_et(game.get("start_time_utc"))
    game_date = format_game_date(game.get("game_date"))
    live = is_live(game.get("start_time_utc"))

    stamp_label = "Game time"
    stamp_time = game_time
    stamp_date = game_date

    live_pill = (
        '<span style="font-family:DM Mono,monospace;font-size:9px;font-weight:700;'
        'letter-spacing:0.1em;color:#ef4444;background:#ef444418;'
        'border:1px solid #ef444430;padding:2px 7px;border-radius:3px;'
        'margin-left:2px;">LIVE</span>'
        if live
        else ""
    )

    subtitle = f"{away_name} at {home_name}"
    if venue:
        subtitle += f" · {venue}"

    st.markdown(
        '<div class="pe-game-header" style="padding:10px 0 14px;'
        'border-bottom:1px solid #ffffff0f;margin-bottom:16px;">'
        '<div style="min-width:0;">'
        '<div style="display:flex;align-items:center;gap:8px;">'
        f'<span style="font-family:\'DM Mono\',monospace;font-size:10px;font-weight:700;'
        f'color:{ACCENT};letter-spacing:0.14em;text-transform:uppercase;">{sport}</span>'
        f"{live_pill}</div>"
        '<div style="font-size:16px;font-weight:700;color:#f0f0f5;'
        f'margin-top:8px;line-height:1.35;">{html.escape(subtitle)}</div>'
        "</div>"
        '<div style="text-align:right;flex-shrink:0;">'
        f'<div class="pe-panel-title">{stamp_label}</div>'
        '<div style="font-family:\'DM Mono\',monospace;font-size:11px;color:#9090a8;'
        f'margin-top:3px;">{html.escape(stamp_time)}</div>'
        '<div style="font-family:\'DM Mono\',monospace;font-size:9px;color:#56566a;'
        f'letter-spacing:0.06em;margin-top:1px;">{html.escape(stamp_date)}</div>'
        "</div></div>",
        unsafe_allow_html=True,
    )

    props_tab, matchup_tab = st.tabs(["Props", "Matchup"])

    with props_tab:
        _render_props(sport, schedule_id, [away_key, home_key])

    with matchup_tab:
        _render_matchup(sport, schedule_id, market_row=game)

        game_lines = _game_lines_for(sport, game)
        with st.container(key="game_odds_poly"):
            odds_col, pm_col = st.columns([1, 1], gap="medium")
            with odds_col:
                render_game_odds_card(game, game_lines, sport)
            with pm_col:
                with st.container(key="pred_markets_panel"):
                    st.markdown(
                        '<div class="ph-odds-header">'
                        '<div class="ph-odds-title"><span class="ph-odds-bar"></span>'
                        "Prediction Markets</div>"
                        "</div>",
                        unsafe_allow_html=True,
                    )
                    render_kalshi_game_card(sport, schedule_id)
                    st.markdown(
                        '<div class="ph-odds-subhead">Polymarket</div>',
                        unsafe_allow_html=True,
                    )
                    _render_polymarket(sport, schedule_id)
