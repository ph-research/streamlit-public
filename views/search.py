import pandas as pd
import streamlit as st

from components import nav
from components.matchup_card import render_matchup_card
from components.search_cards import (
    render_props_summary,
    render_result_card,
    render_roster,
)
from config import PROP_MARKETS, SPORTS
from data.loaders import load_all_search_index, load_matchup, load_props
from utils.errors import log_exception
from utils.formatting import safe_str
from utils.search import normalize, search
from utils.theme import icon_markdown

SPORT_OPTIONS = ["All", *SPORTS]


def _header() -> None:
    nav.render(active="search", subtitle="Search · Players · Teams · Props")
    st.divider()


def _render_results(results: pd.DataFrame, index: pd.DataFrame) -> None:
    groups = (("Players", "player"), ("Teams", "team"))
    rendered = False

    for label, entity_type in groups:
        subset = results[results["entity_type"] == entity_type]
        if subset.empty:
            continue

        rendered = True
        with st.expander(f"{label} · {len(subset)}", expanded=False):
            for _, row in subset.iterrows():
                sport = safe_str(row.get("sport"), "NBA")
                render_result_card(row)

                if entity_type == "player":
                    with st.expander(
                        f"{icon_markdown('chart-simple.svg')} Today's props"
                    ):
                        _render_player_panel(row, sport)
                else:
                    with st.expander(
                        "Matchup & roster",
                        icon=":material/groups:",
                    ):
                        _render_team_panel(row, index, sport)

    if not rendered:
        st.info("No players or teams matched that search.")


def _render_player_panel(row, sport: str) -> None:
    props = _load_player_props(
        sport,
        safe_str(row.get("entity_id")),
        safe_str(row.get("name_norm")),
    )
    if not props:
        st.markdown(
            '<div style="font-family:\'DM Mono\',monospace;font-size:10px;color:#56566a;'
            'padding:4px 0;">No props today.</div>',
            unsafe_allow_html=True,
        )
        return

    render_props_summary(props)
    _render_open_game(row, f"{sport}_{safe_str(row.get('entity_id'))}")


def _render_team_panel(row, index: pd.DataFrame, sport: str) -> None:
    game_id = safe_str(row.get("game_id"))
    matchup = _load_matchup_row(sport, game_id)
    if matchup is not None:
        render_matchup_card(matchup, sport)
    elif game_id:
        st.caption("No matchup card has been published for this game yet.")

    team_abbr = safe_str(row.get("team_abbr"))
    roster = index[
        (index["sport"] == sport)
        & (index["entity_type"] == "player")
        & (index["team_abbr"] == team_abbr)
    ]
    with st.container(height=300, border=False):
        render_roster(roster)

    _render_open_game(row, f"{sport}_{safe_str(row.get('entity_id'))}")


def _load_player_props(sport: str, player_id: str, name_norm: str) -> list[dict]:
    props: list[dict] = []
    for market, _ in PROP_MARKETS.get(sport, []):
        try:
            df = load_props(sport, market)
        except Exception:
            continue

        if df is None or df.empty:
            continue

        subset = df.head(0)
        if "player_id" in df.columns:
            subset = df[df["player_id"].astype(str) == str(player_id)]

        if subset.empty and "player_name" in df.columns:
            subset = df[
                df["player_name"].fillna("").map(normalize) == normalize(name_norm)
            ]

        if not subset.empty:
            props.append(subset.iloc[0].to_dict())

    return props


def _load_matchup_row(sport: str, game_id: str):
    if not game_id:
        return None

    try:
        df = load_matchup(sport)
    except Exception:
        return None

    if df is None or df.empty or "game_id" not in df.columns:
        return None

    match = df[df["game_id"].astype(str) == str(game_id)]
    return None if match.empty else match.iloc[0]


def _render_open_game(row, key: str) -> None:
    game_id = safe_str(row.get("game_id"))
    sport = safe_str(row.get("sport"), "NBA")
    if not game_id:
        return

    if st.button("Open Game →", key=f"open_game_{key}", use_container_width=True):
        st.session_state["selected_game"] = game_id
        st.session_state["selected_sport"] = sport
        st.switch_page("app.py")


def render() -> None:
    _header()

    search_col, filter_col = st.columns([2.4, 1], vertical_alignment="bottom")
    with search_col:
        query = st.text_input(
            "Search players or teams",
            key="search_query",
            placeholder="jokic · cavs · sga · mcdavid",
            label_visibility="collapsed",
        )
    with filter_col:
        sport = st.segmented_control(
            "sport_filter",
            options=SPORT_OPTIONS,
            default=st.session_state.get("search_sport", "All"),
            label_visibility="collapsed",
        )
    sport = sport or "All"
    st.session_state["search_sport"] = sport

    try:
        index = load_all_search_index()
    except Exception:
        log_exception("Could not load the search index")
        st.error("Could not load the search index.")
        return

    if index.empty:
        st.info(
            "No search index has been published yet. Run the sport's "
            "streamlit_search.sql export first."
        )
        return

    errors = getattr(index, "attrs", {}).get("errors", {})
    if errors:
        st.caption(
            "Search index missing for "
            + ", ".join(sorted(errors))
            + " · results only include the sports that loaded."
        )

    if not normalize(query):
        st.markdown(
            '<div style="font-family:\'DM Mono\',monospace;font-size:10px;color:#56566a;'
            'letter-spacing:0.04em;padding:8px 0 14px;">'
            "Try <span style='color:#9090a8;'>jokic</span>, "
            "<span style='color:#9090a8;'>cavs</span>, "
            "<span style='color:#9090a8;'>sga</span>, "
            "<span style='color:#9090a8;'>gilgous</span>, "
            "<span style='color:#9090a8;'>mcdavid</span>."
            "</div>",
            unsafe_allow_html=True,
        )
        return

    results = search(index, query, sport=sport, limit=25)

    st.markdown(
        '<div style="font-family:\'DM Mono\',monospace;font-size:9px;color:#56566a;'
        'letter-spacing:0.08em;text-transform:uppercase;margin-bottom:7px;">'
        f"Results · {len(results)}</div>",
        unsafe_allow_html=True,
    )
    _render_results(results, index)
