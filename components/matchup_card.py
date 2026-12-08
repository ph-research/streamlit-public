import html

import streamlit as st

from utils.formatting import as_list, coerce_float, fmt, safe_str, signed
from utils.teams import logo_url, team_color
from utils.theme import ACCENT, DANGER, MUTED


def _mix_hex(color: str, other: str, weight: float) -> str:
    first = color.lstrip("#")
    second = other.lstrip("#")
    channels = [
        round(
            int(first[index:index + 2], 16) * (1 - weight)
            + int(second[index:index + 2], 16) * weight
        )
        for index in (0, 2, 4)
    ]
    return "#" + "".join(f"{value:02x}" for value in channels)


def _tone_vars(scope: str, color: str) -> str:
    return (
        f"--{scope}:{color};--{scope}-tone:{color};--{scope}-soft:{color}2e;"
        f"--{scope}-border:{color}99;"
        f"--{scope}-glow:{color}66;--{scope}-light:{_mix_hex(color, '#ffffff', 0.24)};"
        f"--{scope}-dark:{_mix_hex(color, '#000000', 0.2)};"
    )


def _logo(sport: str, team: str, size: int = 38) -> str:
    url = logo_url(sport, team)
    if not url:
        return ""
    return (
        f'<div style="width:{size}px;height:{size}px;flex-shrink:0;'
        f"background-image:url('{html.escape(url)}');background-size:contain;"
        "background-position:center;background-repeat:no-repeat;\"></div>"
    )


_CALENDAR_ICON = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
    'stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" '
    'height="17" rx="2"/><path d="M3 9h18M8 2v4M16 2v4"/></svg>'
)

_TARGET_ICON = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
    'stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/>'
    '<circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.4"/></svg>'
)

_CHART_ICON = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
    'stroke-linecap="round" stroke-linejoin="round"><path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/></svg>'
)


def _ml_text(value) -> str:
    number = coerce_float(value)
    if number is None:
        return ""
    number = int(number)
    if number > 0:
        return f"pay +{number} (a $100 bet wins ${number})"
    return f"are {number} (risk ${abs(number)} to win $100)"


def _market_sentence(
    market_row,
    favorite: str,
    away: str,
    home: str,
    away_name: str,
    home_name: str,
    sport: str = "",
) -> str:
    unit = "goals" if safe_str(sport).upper() == "NHL" else "points"
    spread = coerce_float(market_row.get("home_spread", market_row.get("spread_line")))
    fav_team = favorite
    if not fav_team and spread is not None:
        fav_team = home if spread < 0 else away
    fav_name = (
        home_name
        if fav_team == home and home_name
        else away_name
        if fav_team == away and away_name
        else fav_team
    )

    parts = []
    if spread is not None and fav_team:
        fav_spread = spread if fav_team == home else -spread
        if abs(fav_spread) < 0.5:
            parts.append("The game is close to a pick'em.")
        else:
            parts.append(f"{fav_name} are favored by {abs(fav_spread):.1f} {unit}.")

    total = coerce_float(market_row.get("total_line"))
    if total is not None:
        parts.append(f"The game total is set at {total:.1f} {unit}.")

    away_ml = coerce_float(market_row.get("away_moneyline"))
    home_ml = coerce_float(market_row.get("home_moneyline"))
    ml_bits = []
    if away_ml is not None:
        ml_bits.append(f"{away_name or away} {_ml_text(away_ml)}")
    if home_ml is not None:
        ml_bits.append(f"{home_name or home} {_ml_text(home_ml)}")
    if ml_bits:
        parts.append("Moneyline: " + "; ".join(ml_bits) + ".")

    return " ".join(parts)


def _stat_row(stat: dict) -> str:
    label = html.escape(str(stat.get("label") or ""))
    away_display = html.escape(str(stat.get("away_display") or "—"))
    home_display = html.escape(str(stat.get("home_display") or "—"))
    away_value = abs(coerce_float(stat.get("away_value"), 0) or 0)
    home_value = abs(coerce_float(stat.get("home_value"), 0) or 0)
    better = str(stat.get("better") or "even")

    maximum = max(away_value, home_value)
    away_pct = 0 if maximum == 0 else away_value / maximum * 100
    home_pct = 0 if maximum == 0 else home_value / maximum * 100
    if away_value > 0:
        away_pct = max(away_pct, 4)
    if home_value > 0:
        home_pct = max(home_pct, 4)

    away_class = " is-win" if better == "away" else " is-neutral"
    home_class = " is-win" if better == "home" else " is-neutral"

    return (
        '<div class="ph-stat-row">'
        f'<span class="ph-stat-val ph-stat-val-away{" is-win" if better == "away" else ""}">'
        f"{away_display}</span>"
        '<div class="ph-stat-track">'
        f'<div class="ph-stat-fill ph-stat-fill-away{away_class}" '
        f'style="width:{away_pct:.1f}%;"></div>'
        "</div>"
        f'<span class="ph-stat-label">{label}</span>'
        '<div class="ph-stat-track">'
        f'<div class="ph-stat-fill ph-stat-fill-home{home_class}" '
        f'style="width:{home_pct:.1f}%;"></div>'
        "</div>"
        f'<span class="ph-stat-val ph-stat-val-home{" is-win" if better == "home" else ""}">'
        f"{home_display}</span>"
        "</div>"
    )


def _form_tile(sport: str, team: str, pts, opp_pts, wins, games, tone: str) -> str:
    wins = int(coerce_float(wins, 0) or 0)
    games = int(coerce_float(games, 0) or 0)
    losses = max(0, games - wins)
    color = team_color(sport, team)
    return (
        f'<div class="ph-form-tile ph-form-{tone}" style="{_tone_vars("tone", color)}">'
        f'<div class="ph-form-logo">{_logo(sport, team, 38)}</div>'
        '<div class="ph-form-main">'
        f'<div class="ph-form-team">{html.escape(team)}'
        '<span class="ph-form-l5">L5</span></div>'
        f'<div class="ph-form-record">{wins}-{losses}</div>'
        "</div>"
        '<div class="ph-form-right">'
        f'<div class="ph-form-pf">{fmt(pts)}<span>PF</span></div>'
        f'<div class="ph-form-pa">{fmt(opp_pts)}<span>PA</span></div>'
        "</div>"
        "</div>"
    )


def _tile(label: str, value: str, sub: str = "", color: str = "") -> str:
    value_style = f' style="color:{color};"' if color else ""
    sub_html = f'<div class="ph-prop-metric-sub">{html.escape(sub)}</div>' if sub else ""
    return (
        '<div class="ph-prop-metric">'
        f'<div class="ph-prop-metric-value"{value_style}>{html.escape(value)}</div>'
        f'<div class="ph-prop-metric-label">{html.escape(label)}</div>'
        + sub_html
        + "</div>"
    )


def _script_panel(row) -> str:
    """Pace, model total and blowout risk from feature_team_pace."""
    pace = coerce_float(row.get("proj_possessions"))
    model_total = coerce_float(row.get("model_total"))
    market_total = coerce_float(row.get("market_total"))
    edge = coerce_float(row.get("total_edge"))
    spread = coerce_float(row.get("spread_line"))
    risk = safe_str(row.get("blowout_risk")).upper()
    note = safe_str(row.get("blowout_note"))

    # NBA-only for now: the pace/rating model needs possessions, which the
    # other sports' matchup exports do not carry yet.
    if pace is None and model_total is None:
        return ""

    cells = []
    if pace is not None:
        cells.append(_tile("Proj possessions", f"{pace:.1f}"))
    if model_total is not None:
        cells.append(_tile("Model total", f"{model_total:.1f}"))
    if market_total is not None:
        cells.append(_tile("Market total", f"{market_total:.1f}"))
    if edge is not None:
        color = ACCENT if edge >= 2 else DANGER if edge <= -2 else MUTED
        cells.append(_tile("Total edge", signed(edge, 1), "model − market", color))
    if spread is not None:
        cells.append(
            _tile(
                "Spread",
                signed(spread, 1),
                f"blowout {risk.lower()}" if risk else "game script",
                DANGER if risk == "HIGH" else "",
            )
        )

    if not cells:
        return ""

    head = '<div class="ph-script-head"><span class="ph-script-title">Game script</span>'
    if note:
        head += f'<span class="ph-script-note">{html.escape(note)}</span>'
    head += "</div>"

    return (
        '<div class="ph-script-panel">'
        + head
        + '<div class="ph-prop-metrics">' + "".join(cells) + "</div>"
        + "</div>"
    )


def _h2h_block(row, sport: str) -> str:
    title = (
        '<div class="ph-h2h-title">Last meetings</div>'
    )
    meetings = as_list(row.get("h2h"))
    if not meetings:
        return (
            '<div class="ph-h2h">'
            + title
            + '<div class="ph-h2h-empty">No recent meetings in the loaded history.</div>'
            "</div>"
        )

    rows = []
    for meeting in meetings[:5]:
        if not isinstance(meeting, dict):
            continue
        home = html.escape(str(meeting.get("home_team") or ""))
        away = html.escape(str(meeting.get("away_team") or ""))
        home_score = html.escape(str(meeting.get("home_score") or ""))
        away_score = html.escape(str(meeting.get("away_score") or ""))
        winner_raw = str(meeting.get("winner") or "")
        winner = html.escape(winner_raw)
        note = html.escape(str(meeting.get("note") or sport))
        date = html.escape(str(meeting.get("game_date") or ""))
        winner_color = team_color(sport, winner_raw)

        rows.append(
            '<div class="ph-h2h-row">'
            f'<span class="ph-h2h-date">{_CALENDAR_ICON}{date}</span>'
            f'<span class="ph-h2h-match">{away} @ {home}</span>'
            f'<span class="ph-h2h-score">{away_score} - {home_score}</span>'
            f'<span class="ph-h2h-winner" style="color:{winner_color};'
            f'border-color:{winner_color}66;background:{winner_color}18;'
            f'box-shadow:0 0 10px {winner_color}26;">{winner}</span>'
            f'<span class="ph-h2h-note">{note}</span>'
            "</div>"
        )

    return '<div class="ph-h2h">' + title + "".join(rows) + "</div>"


def render_matchup_card(row, sport: str, market_row=None) -> None:
    home = str(row.get("home_team") or "")
    away = str(row.get("away_team") or "")
    home_name = str(row.get("home_team_name") or "")
    away_name = str(row.get("away_team_name") or "")
    market_row = market_row if market_row is not None else row
    home_name = safe_str(market_row.get("home_team_name")) or home_name
    away_name = safe_str(market_row.get("away_team_name")) or away_name
    market_favorite = safe_str(market_row.get("market_favorite_team"))
    favorite = market_favorite or safe_str(row.get("favorite_team"))
    model_favorite = safe_str(row.get("favorite_team"))
    model_reason = safe_str(row.get("favorite_reason"))
    data_note = safe_str(row.get("data_note"))

    market_sentence = _market_sentence(
        market_row, favorite, away, home, away_name, home_name, sport
    )
    stats_html = "".join(
        _stat_row(stat) for stat in as_list(row.get("stats")) if isinstance(stat, dict)
    )

    form_html = (
        '<div class="ph-form-grid">'
        + _form_tile(
            sport,
            away,
            row.get("away_l5_pts"),
            row.get("away_l5_opp_pts"),
            row.get("away_l5_wins"),
            row.get("away_l5_games"),
            "away",
        )
        + _form_tile(
            sport,
            home,
            row.get("home_l5_pts"),
            row.get("home_l5_opp_pts"),
            row.get("home_l5_wins"),
            row.get("home_l5_games"),
            "home",
        )
        + "</div>"
    )

    lean_rows = []
    if market_favorite:
        lean_rows.append(
            (
                "Favorite",
                market_favorite,
                market_sentence or "No market line is available right now.",
            )
        )
    if model_favorite:
        lean_rows.append(
            (
                "Model lean",
                model_favorite,
                model_reason or "No model lean is available right now.",
            )
        )

    lean_html = ""
    if lean_rows:
        blocks = []
        for label, team, detail in lean_rows:
            is_market = label == "Favorite"
            tone = "market" if is_market else "model"
            icon = _TARGET_ICON if is_market else _CHART_ICON
            color = team_color(sport, team)
            blocks.append(
                f'<div class="ph-lean-row" style="--lean-tone:{color};">'
                '<div class="ph-lean-left">'
                '<div class="ph-lean-head">'
                f"{icon}<span>{html.escape(label)}</span></div>"
                f'<span class="ph-lean-pill ph-lean-pill-{tone}" '
                f'style="color:{color};border-color:{color}66;background:{color}18;'
                f'box-shadow:0 0 10px {color}26;">'
                f"{html.escape(team)}</span>"
                "</div>"
                '<div class="ph-lean-divider"></div>'
                f'<div class="ph-lean-detail">{html.escape(detail or "")}</div>'
                "</div>"
            )
        lean_html = '<div class="ph-lean-card">' + "".join(blocks) + "</div>"

    note_html = ""
    if data_note:
        note_html = (
            '<div class="ph-note">'
            + html.escape(data_note)
            + "</div>"
        )

    legend_html = (
        '<div class="ph-stat-legend">'
        '<div class="ph-stat-legend-team">'
        + _logo(sport, away, 20)
        + f'<span class="ph-stat-legend-abbr">{html.escape(away)}</span>'
        "</div>"
        '<div class="ph-stat-legend-center">'
        '<span class="ph-stat-legend-line ph-stat-legend-line-left"></span>'
        '<span class="ph-stat-legend-text">Stat vs stat</span>'
        '<span class="ph-stat-legend-line ph-stat-legend-line-right"></span>'
        "</div>"
        '<div class="ph-stat-legend-team ph-stat-legend-team-home">'
        f'<span class="ph-stat-legend-abbr">{html.escape(home)}</span>'
        + _logo(sport, home, 20)
        + "</div>"
        "</div>"
    )

    away_color = team_color(sport, away)
    home_color = team_color(sport, home)

    html_card = (
        f'<div class="ph-matchup-card" style="{_tone_vars("away", away_color)}'
        f'{_tone_vars("home", home_color)}">'
        + form_html
        + '<div class="ph-stat-panel">'
        + legend_html
        + stats_html
        + "</div>"
        + _script_panel(row)
        + _h2h_block(row, sport)
        + lean_html
        + note_html
        + "</div>"
    )

    st.markdown(html_card, unsafe_allow_html=True)
