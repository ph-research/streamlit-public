import pandas as pd
import streamlit as st

from components import nav, news_feed
from components.cards import render_game_card
from components.trend_cards import render_trend_card
from config import LLM_NEWS_SPORTS, SPORTS
from data.loaders import load_schedule, load_trends
from utils.errors import log_exception
from utils.theme import ACCENT, DIM, TEXT, inject_theme
from utils.widgets import stable_segmented_control
from views import explore


def _header() -> None:
    nav.render(active="slate")
    st.divider()


def _section_header(title: str, meta: str = "") -> None:
    meta_html = (
        f'<span style="font-family:DM Mono,monospace;font-size:10px;color:{DIM};'
        f'letter-spacing:0.08em;text-transform:uppercase;">{meta}</span>'
        if meta
        else ""
    )
    st.markdown(
        '<div style="display:flex;align-items:baseline;gap:10px;margin:18px 0 14px;">'
        f'<span style="width:3px;height:14px;background:{ACCENT};border-radius:2px;"></span>'
        f'<span style="font-family:Syne,sans-serif;font-size:16px;font-weight:800;'
        f'color:{TEXT};">{title}</span>'
        f"{meta_html}"
        "</div>",
        unsafe_allow_html=True,
    )


def _render_slate(sport: str) -> None:
    try:
        df = load_schedule(sport)
    except Exception:
        log_exception(f"Could not load the {sport} schedule export")
        st.error(f"Could not load the {sport} schedule export.")
        return

    _section_header(f"{sport} Slate", f"{len(df)} games")

    if df.empty:
        st.info(f"No {sport} games scheduled for today.")
        return

    cols = st.columns(2, gap="medium")
    for i, (_, game) in enumerate(df.iterrows()):
        with cols[i % 2]:
            render_game_card(game, sport)
            st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)


def _on_slate_only(df: pd.DataFrame, only_slate: bool) -> pd.DataFrame:
    if not only_slate or "is_on_slate" not in df.columns:
        return df

    mask = (
        df["is_on_slate"]
        .fillna(False)
        .astype(str)
        .str.lower()
        .isin(["true", "1", "yes"])
    )
    return df[mask]


def _category_rows(df: pd.DataFrame, category: str, limit: int) -> pd.DataFrame:
    rows = df[df["category"] == category]
    if rows.empty:
        return rows
    return rows.sort_values("rank").head(limit)


def _render_cards(rows: pd.DataFrame, category: str) -> None:
    cols = st.columns(2, gap="medium")
    for i, (_, row) in enumerate(rows.iterrows()):
        with cols[i % 2]:
            render_trend_card(row, category)


def _trend_dropdown(
    df: pd.DataFrame,
    category: str,
    title: str,
    meta: str,
    empty_text: str,
    limit: int = 5,
    expanded: bool = False,
) -> None:
    rows = _category_rows(df, category, limit)
    count = len(rows)
    label = f"{title} · {count}" if count else f"{title} · 0"

    with st.container(key=f"trend_sec_{category}"):
        with st.expander(label, expanded=expanded):
            if meta:
                st.caption(meta)
            if rows.empty:
                st.caption(empty_text)
            else:
                _render_cards(rows, category)


def _render_trends(sport: str) -> None:
    try:
        df = load_trends(sport)
    except Exception:
        log_exception(f"Could not load the {sport} trends export")
        st.info(f"Trends are not published for {sport} yet.")
        return

    if df.empty:
        st.info(f"No {sport} trends export yet.")
        return

    if "is_on_slate" in df.columns:
        slate_mask = (
            df["is_on_slate"]
            .fillna(False)
            .astype(str)
            .str.lower()
            .isin(["true", "1", "yes"])
        )
        has_slate = bool(slate_mask.any())
    else:
        has_slate = False

    only_slate = st.toggle(
        "Today's slate only",
        value=has_slate,
        key=f"trends_slate_only_{sport}",
        help="Turn off to rank the full league for form and market-beating sections.",
    )
    view = _on_slate_only(df, only_slate)

    over_empty = (
        "No qualifying over performers on today's slate. "
        "Turn off 'Today's slate only' to see league-wide form."
        if only_slate
        else "No qualifying over performers right now."
    )
    _trend_dropdown(
        view,
        "over_performer",
        "Over Performers",
        "L5 vs season baseline",
        over_empty,
        expanded=True,
    )

    under_empty = (
        "No qualifying under performers on today's slate. "
        "Turn off 'Today's slate only' to see league-wide form."
        if only_slate
        else "No qualifying under performers right now."
    )
    _trend_dropdown(
        view,
        "under_performer",
        "Under Performers",
        "L5 vs season baseline",
        under_empty,
    )

    _trend_dropdown(
        view,
        "consistent_over",
        "Consistent Over",
        "8+ graded props · closing line",
        "Consistency requires 8 graded props. Sample is still building.",
    )

    _trend_dropdown(
        view,
        "consistent_under",
        "Consistent Under",
        "8+ graded props · closing line",
        "Consistency requires 8 graded props. Sample is still building.",
    )

    _trend_dropdown(
        view,
        "watch",
        "Players to Watch",
        "Today's slate · form, line gap, line move",
        "No watchlist triggers on today's slate.",
        limit=6,
    )


def render() -> None:
    inject_theme()
    _header()

    # Stable key: feeding the selection back in as ``default`` changes the
    # widget id every switch, which swallows the next click.
    sport = stable_segmented_control(
        "sport_selector",
        options=SPORTS,
        key="sport_selector",
        default=SPORTS[0],
        external_key="selected_sport",
    )

    labels = ["Slate", "Trends", "Screen"]
    # NBA/NFL use Telegram + AI; NHL is AI-only until a channel is added.
    if sport.upper() in LLM_NEWS_SPORTS:
        labels.append("News")

    slate_tab, trends_tab, screen_tab, *extra_tabs = st.tabs(labels)
    with slate_tab:
        _render_slate(sport)
    with trends_tab:
        _render_trends(sport)
    with screen_tab:
        explore.render(sport)
    if extra_tabs:
        with extra_tabs[0]:
            _section_header(f"{sport} Intel Feed")
            news_feed.render(sport)
