import html

import streamlit as st

from utils.formatting import (
    coerce_float,
    fmt,
    format_game_date,
    format_time_et,
    format_venue,
    is_live,
    odds,
    safe_str,
    signed,
)
from utils.teams import logo_url

_CALENDAR_ICON = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
    'stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" '
    'height="17" rx="2"/><path d="M3 9h18M8 2v4M16 2v4"/></svg>'
)

_CLOCK_ICON = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
    'stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/>'
    '<path d="M12 7v5l3 2"/></svg>'
)

_PIN_ICON = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
    'stroke-linecap="round" stroke-linejoin="round"><path d="M12 21s7-5.4 7-11a7 '
    '7 0 1 0-14 0c0 5.6 7 11 7 11z"/><circle cx="12" cy="10" r="2.6"/></svg>'
)

_WATERMARK_ASSETS = {
    "NBA": "basketballwatermark.png",
    "NFL": "footballwatermark.png",
    "NHL": "hockypuckwatermark.png",
}


def _watermark_html(sport: str) -> str:
    upper = sport.upper()
    if upper not in _WATERMARK_ASSETS:
        return ""
    return (
        f'<div class="ph-card-watermark ph-card-watermark-{upper.lower()}"></div>'
    )


def _team_row(sport: str, abbr: str, name: str, side: str) -> str:
    logo = logo_url(sport, abbr)
    logo_html = (
        f'<img src="{html.escape(logo, quote=True)}" alt="{html.escape(abbr)}" '
        'loading="lazy" />'
        if logo
        else ""
    )
    return (
        '<div class="ph-team">'
        f'<div class="ph-team-logo">{logo_html}</div>'
        '<div class="ph-team-id">'
        f'<div class="ph-team-abbr">{html.escape(abbr.upper())}</div>'
        f'<div class="ph-team-name">{html.escape(name)}</div>'
        "</div>"
        f'<span class="ph-side ph-side-{side.lower()}">'
        f"{html.escape(side)}</span>"
        "</div>"
    )


def _market_strip(game) -> str:
    if not any(
        coerce_float(game.get(key)) is not None
        for key in ("away_moneyline", "home_moneyline", "total_line", "home_spread")
    ):
        return ""

    values = (
        ("Moneyline", f"{odds(game.get('away_moneyline'))} / {odds(game.get('home_moneyline'))}"),
        ("Total", fmt(game.get("total_line"))),
        ("Spread", signed(game.get("home_spread"))),
    )

    cells = "".join(
        '<div class="ph-market-cell">'
        f'<div class="ph-market-label">{html.escape(label)}</div>'
        f'<div class="ph-market-value">{html.escape(value)}</div>'
        "</div>"
        for label, value in values
    )

    return f'<div class="ph-market">{cells}</div>'


def render_game_card(game, sport: str) -> None:
    away_abbr = safe_str(game.get("away_team_abbr"), "AWY")
    home_abbr = safe_str(game.get("home_team_abbr"), "HME")
    away_name = safe_str(game.get("away_team_name"), "")
    home_name = safe_str(game.get("home_team_name"), "")
    venue = format_venue(game.get("venue_name"))
    schedule_id = safe_str(game.get("schedule_id"), "")

    game_time = format_time_et(game.get("start_time_utc"))
    game_date = format_game_date(game.get("game_date"))
    live = is_live(game.get("start_time_utc"))

    live_badge = (
        '<span class="ph-live-badge">LIVE</span>' if live else ""
    )

    body_html = (
        '<div class="ph-card-aura"></div>'
        + _watermark_html(sport)
        + '<div class="ph-card-meta">'
        f'<span class="ph-meta-item ph-meta-date">{_CALENDAR_ICON}'
        f"{html.escape(game_date)}</span>"
        f'<span class="ph-meta-item">{_CLOCK_ICON}{html.escape(game_time)}'
        f"{live_badge}</span>"
        "</div>"
        + _team_row(sport, away_abbr, away_name, "Away")
        + '<div class="ph-team-divider"></div>'
        + _team_row(sport, home_abbr, home_name, "Home")
        + _market_strip(game)
    )

    venue_html = (
        f'<span class="ph-venue">{_PIN_ICON}'
        f"{html.escape(venue)}</span>"
    )

    with st.container(key=f"gamecard_{sport}_{schedule_id}", gap=None):
        st.markdown(body_html, unsafe_allow_html=True)
        with st.container(
            key=f"gamefooter_{sport}_{schedule_id}",
            horizontal=True,
            vertical_alignment="center",
            horizontal_alignment="distribute",
            gap="small",
        ):
            st.markdown(venue_html, unsafe_allow_html=True)
            if st.button(
                "View Game →",
                key=f"game_{sport}_{schedule_id}",
                help=f"Open {away_abbr} at {home_abbr}",
            ):
                st.session_state["selected_game"] = schedule_id
                st.session_state["selected_sport"] = sport
                st.rerun()
