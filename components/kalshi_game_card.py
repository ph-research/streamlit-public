"""Kalshi game moneyline, rendered next to the Polymarket embed.

Kalshi's ``KXNBAGAME`` series is one binary contract per team, so the yes-mid
price is already an implied win probability. The pipeline normalizes the two
sides to 100 (removing the bid/ask overround) and ships them as
``data/nba/streamlit/kalshi_game.ndjson``.

This card is deliberately read-only context: it never feeds the book odds, the
book counts, or the slate moneyline.
"""

import html

import streamlit as st

from config import KALSHI_GAME_EXPORT_KEYS
from data.loaders import load_kalshi_game
from utils.errors import log_exception
from utils.formatting import coerce_float, relative_age, safe_str
from utils.theme import ACCENT, DANGER, DIM, INFO, MUTED, TEXT

_KALSHI_ICON = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
    'stroke-linecap="round" stroke-linejoin="round" style="width:15px;height:15px;'
    'flex-shrink:0;"><path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/></svg>'
)


def _volume(value) -> str:
    number = coerce_float(value)
    if number is None:
        return ""
    if number >= 1_000_000:
        return f"{number / 1_000_000:.1f}M"
    if number >= 1_000:
        return f"{number / 1_000:.1f}k"
    return f"{number:.0f}"


def render_kalshi_game_card(sport: str, schedule_id: str) -> None:
    """Render the Kalshi moneyline for one game. Renders nothing when absent."""
    if sport not in KALSHI_GAME_EXPORT_KEYS:
        return

    try:
        df = load_kalshi_game(sport)
    except Exception as exc:
        log_exception(f"Could not load the {sport} Kalshi export", exc)
        st.caption("Kalshi export unavailable right now.")
        return

    if df.empty or "schedule_id" not in df.columns:
        return

    match = df[df["schedule_id"].astype(str) == str(schedule_id)]
    if match.empty:
        return

    row = match.iloc[0]
    away_pct = coerce_float(row.get("away_win_prob_norm"))
    home_pct = coerce_float(row.get("home_win_prob_norm"))
    if away_pct is None or home_pct is None:
        return

    away = safe_str(row.get("away_team_abbr"), "AWY").upper()
    home = safe_str(row.get("home_team_abbr"), "HME").upper()

    age, stale = relative_age(row.get("collected_at"))
    age_color = DANGER if stale else MUTED
    age_html = (
        f'<span style="margin-left:auto;font-family:\'DM Mono\',monospace;'
        f'font-size:8.5px;letter-spacing:0.05em;color:{age_color};">'
        f"{html.escape(age)} ago</span>"
        if age
        else ""
    )

    volume = _volume(row.get("volume"))
    volume_html = (
        f'<span style="margin-left:auto;">vol {html.escape(volume)}</span>'
        if volume
        else ""
    )

    st.markdown(
        '<div style="padding:11px 13px;border-radius:11px;border:1px solid #ff90003d;'
        'background:radial-gradient(180px 110px at 100% 0%, #ff900018, transparent 68%),'
        'linear-gradient(145deg,#1c1c27 0%,#101017 62%,#0c0c12 100%);margin-bottom:10px;">'
        f'<div style="display:flex;align-items:center;gap:7px;color:{ACCENT};">'
        f"{_KALSHI_ICON}"
        '<span style="font-family:\'Syne\',sans-serif;font-size:11px;font-weight:800;'
        f'font-style:italic;letter-spacing:0.04em;text-transform:uppercase;color:{TEXT};">'
        "Kalshi</span>"
        '<span style="font-family:\'DM Mono\',monospace;font-size:8.5px;'
        f'letter-spacing:0.08em;text-transform:uppercase;color:{DIM};">moneyline</span>'
        f"{age_html}</div>"
        '<div style="display:flex;align-items:baseline;justify-content:space-between;'
        "margin-top:9px;font-family:'DM Mono',monospace;font-size:11px;"
        f'color:{TEXT};">'
        f'<span>{html.escape(away)} <b style="color:{INFO};">{away_pct:.1f}%</b></span>'
        f'<span>{html.escape(home)} <b style="color:{ACCENT};">{home_pct:.1f}%</b></span>'
        "</div>"
        '<div style="display:flex;height:6px;margin-top:6px;border-radius:3px;'
        'overflow:hidden;background:#ffffff12;">'
        f'<div style="width:{away_pct:.1f}%;background:{INFO};"></div>'
        f'<div style="width:{home_pct:.1f}%;background:{ACCENT};"></div>'
        "</div>"
        '<div style="display:flex;margin-top:7px;font-family:\'DM Mono\',monospace;'
        f'font-size:9px;letter-spacing:0.04em;color:{DIM};">'
        f"<span>implied {html.escape(away)} {away_pct:.1f} / {html.escape(home)} {home_pct:.1f}</span>"
        f"{volume_html}</div>"
        "</div>",
        unsafe_allow_html=True,
    )
