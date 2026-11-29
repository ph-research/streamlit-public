import html

import streamlit as st

from utils.formatting import coerce_float, fmt, format_time_et, is_live, odds, safe_str
from utils.teams import logo_url


_INJURY_COLORS = {
    "OUT": "#ef4444",
    "DOUBTFUL": "#f59e0b",
    "QUESTIONABLE": "#eab308",
    "PROBABLE": "#3b82f6",
    "GAME TIME DECISION": "#9090a8",
    "DAY TO DAY": "#9090a8",
}

# NBA has no reliable injury source yet; Telegram-derived tags were incomplete
# and stale, so the NBA search export emits empty injury fields. Keep this guard
# so an older cached index cannot surface bad tags.
_INJURY_DISABLED_SPORTS = {"NBA"}


def _injury_enabled(row) -> bool:
    return safe_str(row.get("sport")).upper() not in _INJURY_DISABLED_SPORTS


def _injury_status(row) -> str:
    if not _injury_enabled(row):
        return ""
    return safe_str(row.get("injury_status")).upper()


def _injury_color(status: str) -> str:
    return _INJURY_COLORS.get(status, "#9090a8")


def _injury_as_of(row) -> str:
    for key in ("injury_updated_text", "injury_updated_at"):
        text = safe_str(row.get(key))
        if text:
            return text[:10]
    return ""


def _injury_badge(row, compact: bool = False) -> str:
    status = _injury_status(row)
    if not status:
        return ""

    color = _injury_color(status)
    detail = safe_str(row.get("injury_detail"))
    label = status if compact or not detail else f"{status} · {detail}"
    return (
        f'<span style="font-size:8px;font-weight:700;letter-spacing:0.06em;'
        f'color:{color};background:{color}18;border:1px solid {color}40;'
        "padding:1px 5px;border-radius:3px;text-transform:uppercase;"
        f'white-space:nowrap;">{html.escape(label)}</span>'
    )


def _injury_panel(row) -> str:
    status = _injury_status(row)
    if not status:
        return ""

    color = _injury_color(status)
    detail = safe_str(row.get("injury_detail"))
    as_of = _injury_as_of(row)
    meta = " · ".join(
        part for part in (detail, f"as of {as_of}" if as_of else "") if part
    )
    meta_html = (
        '<span style="font-size:9px;color:#9090a8;font-family:\'DM Mono\',monospace;'
        f'margin-left:6px;">{html.escape(meta)}</span>'
        if meta
        else ""
    )
    return (
        f'<div style="margin-top:10px;background:{color}10;border:1px solid {color}30;'
        'border-radius:6px;padding:7px 9px;display:flex;align-items:center;gap:4px;">'
        f'<span style="font-size:9px;font-weight:700;color:{color};'
        'font-family:\'DM Mono\',monospace;letter-spacing:0.06em;">'
        f"{html.escape(status)}</span>"
        + meta_html
        + "</div>"
    )


def _initials(name: str) -> str:
    return "".join(part[0] for part in str(name or "?").split()[:2]).upper()


def _avatar(row, sport: str, size: int = 48) -> str:
    name = safe_str(row.get("name"), "?")
    entity_type = safe_str(row.get("entity_type"), "player")
    image = safe_str(row.get("headshot_url"))
    if not image and entity_type == "team":
        image = logo_url(sport, safe_str(row.get("team_abbr")))

    bg = (
        f'<div style="width:{size}px;height:{size}px;border-radius:50%;'
        "background:#1e1e2a;overflow:hidden;flex-shrink:0;position:relative;"
        "display:flex;align-items:center;justify-content:center;"
        'border:1px solid #ffffff0a;">'
        f'<span style="font-size:{max(10, size // 4)}px;color:#9090a8;'
        f"font-family:'DM Mono',monospace;\">{html.escape(_initials(name))}</span>"
    )
    if image:
        bg += (
            f'<div style="position:absolute;inset:0;padding:4px;'
            f"background-image:url('{html.escape(image)}');"
            "background-size:contain;background-position:center;"
            "background-repeat:no-repeat;background-origin:content-box;"
            'background-clip:content-box;"></div>'
        )
    return bg + "</div>"


def _stat_chips(stats, max_chips: int = 6) -> str:
    rows = []
    for stat in list(stats or [])[:max_chips]:
        if not isinstance(stat, dict):
            continue
        label = html.escape(safe_str(stat.get("label")))
        display = html.escape(safe_str(stat.get("display")))
        if not label or not display:
            continue
        rows.append(
            '<div style="background:#0d0d14;border:1px solid #ffffff0f;'
            'border-radius:5px;padding:5px 8px;min-width:58px;text-align:center;">'
            f'<div style="font-size:12px;font-weight:700;color:#f0f0f5;'
            f'font-family:\'DM Mono\',monospace;line-height:1.1;">{display}</div>'
            f'<div style="font-size:8px;color:#56566a;font-family:\'DM Mono\',monospace;'
            f'letter-spacing:0.06em;text-transform:uppercase;margin-top:2px;">{label}</div>'
            "</div>"
        )
    if not rows:
        return (
            '<div style="font-size:9px;color:#56566a;font-family:\'DM Mono\',monospace;'
            'padding:4px 0;">No season stats available.</div>'
        )
    return (
        '<div style="display:flex;flex-wrap:wrap;gap:5px;">' + "".join(rows) + "</div>"
    )


def _game_line(row, sport: str) -> str:
    game_id = safe_str(row.get("game_id"))
    opponent = safe_str(row.get("opponent_abbr"))
    if not game_id:
        return (
            '<span style="font-size:9px;color:#56566a;font-family:\'DM Mono\',monospace;'
            'letter-spacing:0.05em;">No game today</span>'
        )

    start = row.get("start_time_utc")
    time_text = format_time_et(start) if start is not None else "TBD"
    live = is_live(start)
    live_pill = (
        '<span style="font-size:8px;font-weight:700;letter-spacing:0.08em;'
        'color:#ef4444;background:#ef444418;border:1px solid #ef444430;'
        'padding:1px 5px;border-radius:3px;margin-left:6px;">LIVE</span>'
        if live
        else ""
    )
    return (
        '<span style="font-size:9px;color:#ff9000;font-family:\'DM Mono\',monospace;'
        'letter-spacing:0.05em;">'
        f"vs {html.escape(opponent)} · {html.escape(time_text)}{live_pill}</span>"
    )


def render_result_card(row, selected: bool = False) -> None:
    sport = safe_str(row.get("sport"), "NBA")
    entity_type = safe_str(row.get("entity_type"), "player")
    name = safe_str(row.get("name"), "Unknown")
    team_abbr = safe_str(row.get("team_abbr"))
    team_name = safe_str(row.get("team_name"))
    position = safe_str(row.get("position"))
    season_source = safe_str(row.get("season_source"), "none")

    border = "#ff9000" if selected else "#ffffff0f"
    subtitle_parts = [part for part in (team_abbr, position) if part]
    subtitle = " · ".join(subtitle_parts)
    if entity_type == "team" and team_name:
        subtitle = f"{team_abbr} · {position}" if position else team_abbr

    injury_badge = _injury_badge(row, compact=True)
    source_badge = ""
    if season_source == "last_season":
        source_badge = (
            '<span style="font-size:8px;color:#f59e0b;background:#f59e0b12;'
            'border:1px solid #f59e0b25;padding:1px 5px;border-radius:3px;'
            'letter-spacing:0.05em;text-transform:uppercase;margin-left:6px;">'
            "Last season</span>"
        )
    elif season_source == "none":
        source_badge = (
            '<span style="font-size:8px;color:#56566a;background:#ffffff06;'
            'border:1px solid #ffffff0a;padding:1px 5px;border-radius:3px;'
            'letter-spacing:0.05em;text-transform:uppercase;margin-left:6px;">'
            "No stats</span>"
        )

    html_card = (
        f'<div style="background:#15151f;border:1px solid {border};'
        'border-radius:10px;padding:10px 12px;margin-bottom:2px;'
        'font-family:Segoe UI,system-ui;">'
        '<div style="display:flex;align-items:center;gap:10px;">'
        + _avatar(row, sport, 44)
        + '<div style="flex:1;min-width:0;">'
        '<div style="display:flex;align-items:center;gap:4px;min-width:0;">'
        f'<span style="font-size:13px;font-weight:700;color:#f0f0f5;'
        f'white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">'
        f"{html.escape(name)}</span>{injury_badge}{source_badge}"
        "</div>"
        '<div style="font-size:9px;color:#9090a8;font-family:\'DM Mono\',monospace;'
        'letter-spacing:0.05em;margin-top:2px;white-space:nowrap;overflow:hidden;'
        'text-overflow:ellipsis;">'
        + html.escape(subtitle or team_name)
        + "</div>"
        + _game_line(row, sport)
        + "</div>"
        '<div style="flex-shrink:0;text-align:right;">'
        '<span style="font-size:8px;color:#56566a;font-family:\'DM Mono\',monospace;'
        'letter-spacing:0.08em;text-transform:uppercase;">'
        + html.escape(sport)
        + "</span>"
        "</div>"
        "</div>"
        '<div style="margin-top:8px;">'
        + _stat_chips(row.get("stats"), max_chips=5)
        + "</div>"
        "</div>"
    )
    st.markdown(html_card, unsafe_allow_html=True)


def render_player_profile(row) -> None:
    sport = safe_str(row.get("sport"), "NBA")
    name = safe_str(row.get("name"), "Unknown")
    team_abbr = safe_str(row.get("team_abbr"))
    team_name = safe_str(row.get("team_name"))
    position = safe_str(row.get("position"))
    season_source = safe_str(row.get("season_source"), "none")

    source = {
        "current": "Current season",
        "last_season": "Last-season fallback",
        "none": "No season stats",
    }.get(season_source, season_source)

    st.markdown(
        '<div style="background:#15151f;border:1px solid #ffffff0f;border-radius:12px;'
        'padding:14px;font-family:Segoe UI,system-ui;">'
        '<div style="display:flex;align-items:center;gap:12px;">'
        + _avatar(row, sport, 62)
        + '<div style="flex:1;min-width:0;">'
        f'<div style="font-size:19px;font-weight:800;color:#f0f0f5;line-height:1.1;">'
        f"{html.escape(name)}</div>"
        '<div style="font-size:10px;color:#9090a8;font-family:\'DM Mono\',monospace;'
        'letter-spacing:0.05em;margin-top:4px;">'
        + html.escape(" · ".join(part for part in (team_abbr, team_name, position) if part))
        + "</div>"
        '<div style="font-size:8px;color:#56566a;font-family:\'DM Mono\',monospace;'
        'letter-spacing:0.07em;text-transform:uppercase;margin-top:5px;">'
        + html.escape(sport) + " · " + html.escape(source)
        + "</div>"
        "</div>"
        "</div>"
        + _injury_panel(row)
        + '<div style="margin-top:12px;">'
        + _stat_chips(row.get("stats"), max_chips=8)
        + "</div>"
        "</div>",
        unsafe_allow_html=True,
    )


def render_team_profile(row) -> None:
    sport = safe_str(row.get("sport"), "NBA")
    name = safe_str(row.get("name"), "Unknown")
    team_abbr = safe_str(row.get("team_abbr"))
    record = safe_str(row.get("position"))
    season_source = safe_str(row.get("season_source"), "none")

    source = {
        "current": "Current season",
        "last_season": "Last-season fallback",
        "none": "No season stats",
    }.get(season_source, season_source)

    st.markdown(
        '<div style="background:#15151f;border:1px solid #ffffff0f;border-radius:12px;'
        'padding:14px;font-family:Segoe UI,system-ui;">'
        '<div style="display:flex;align-items:center;gap:12px;">'
        + _avatar(row, sport, 62)
        + '<div style="flex:1;min-width:0;">'
        f'<div style="font-size:19px;font-weight:800;color:#f0f0f5;line-height:1.1;">'
        f"{html.escape(name)}</div>"
        '<div style="font-size:11px;color:#9090a8;font-family:\'DM Mono\',monospace;'
        'letter-spacing:0.05em;margin-top:4px;">'
        + html.escape(" · ".join(part for part in (team_abbr, record) if part))
        + "</div>"
        '<div style="font-size:8px;color:#56566a;font-family:\'DM Mono\',monospace;'
        'letter-spacing:0.07em;text-transform:uppercase;margin-top:5px;">'
        + html.escape(sport) + " · " + html.escape(source)
        + "</div>"
        "</div>"
        "</div>"
        + _injury_panel(row)
        + '<div style="margin-top:12px;">'
        + _stat_chips(row.get("stats"), max_chips=8)
        + "</div>"
        "</div>",
        unsafe_allow_html=True,
    )


def render_props_summary(props: list[dict]) -> None:
    if not props:
        st.markdown(
            '<div style="font-size:10px;color:#56566a;font-family:\'DM Mono\',monospace;'
            'padding:8px 0;">No props today.</div>',
            unsafe_allow_html=True,
        )
        return

    rows = []
    for row in props:
        market = safe_str(row.get("market_label"), safe_str(row.get("market"), "Market"))
        line = fmt(row.get("line"))
        over = fmt(row.get("over_best_line"))
        over_odds = odds(row.get("over_best_odds"))
        under = fmt(row.get("under_best_line"))
        under_odds = odds(row.get("under_best_odds"))
        take = safe_str(row.get("kalshi_take"), "N/A").upper()
        pm_take = safe_str(row.get("polymarket_take"), "N/A").upper()
        season = fmt(row.get("season_avg"))
        l5 = fmt(row.get("l5_avg"))

        lean_text = {
            "TAKE OVER": "over lean",
            "TAKE UNDER": "under lean",
            "PASS": "even",
        }
        lean_color = {
            "TAKE OVER": "#ff9000",
            "TAKE UNDER": "#3b82f6",
            "PASS": "#9090a8",
        }
        take_label = lean_text.get(take, "n/a")
        take_color = lean_color.get(take, "#56566a")
        pm_take_label = lean_text.get(pm_take, "n/a")
        pm_take_color = lean_color.get(pm_take, "#56566a")

        rows.append(
            '<div style="display:grid;grid-template-columns:1.25fr 0.6fr 1fr 1fr 0.8fr 0.8fr 0.7fr 0.7fr;'
            'gap:6px;align-items:center;padding:6px 0;border-bottom:1px solid #ffffff06;">'
            f'<span style="font-size:10px;color:#d8d8e4;font-family:\'DM Mono\',monospace;">'
            f"{html.escape(market)}</span>"
            f'<span style="font-size:11px;font-weight:700;color:#f0f0f5;'
            f'font-family:\'DM Mono\',monospace;">{html.escape(line)}</span>'
            f'<span style="font-size:9px;color:#9090a8;font-family:\'DM Mono\',monospace;">'
            f"O {html.escape(over)} ({html.escape(over_odds)})</span>"
            f'<span style="font-size:9px;color:#9090a8;font-family:\'DM Mono\',monospace;">'
            f"U {html.escape(under)} ({html.escape(under_odds)})</span>"
            f'<span style="font-size:9px;font-weight:700;color:{take_color};'
            f'font-family:\'DM Mono\',monospace;">K {html.escape(take_label)}</span>'
            f'<span style="font-size:9px;font-weight:700;color:{pm_take_color};'
            f'font-family:\'DM Mono\',monospace;">P {html.escape(pm_take_label)}</span>'
            f'<span style="font-size:9px;color:#9090a8;font-family:\'DM Mono\',monospace;">'
            f"avg {html.escape(season)}</span>"
            f'<span style="font-size:9px;color:#9090a8;font-family:\'DM Mono\',monospace;">'
            f"L5 {html.escape(l5)}</span>"
            "</div>"
        )

    st.markdown(
        '<div style="background:#0d0d14;border:1px solid #ffffff0f;border-radius:8px;'
        'padding:8px 10px;margin:10px 0;">'
        '<div style="font-size:9px;color:#56566a;font-family:\'DM Mono\',monospace;'
        'letter-spacing:0.08em;text-transform:uppercase;margin-bottom:4px;">'
        "Today's props</div>"
        + "".join(rows)
        + "</div>",
        unsafe_allow_html=True,
    )


def render_roster(roster) -> None:
    if roster is None or roster.empty:
        st.markdown(
            '<div style="font-size:10px;color:#56566a;font-family:\'DM Mono\',monospace;'
            'padding:6px 0;">No roster rows in the index.</div>',
            unsafe_allow_html=True,
        )
        return

    ordered = roster.sort_values(["position", "name"])
    rows = []
    for _, player in ordered.iterrows():
        position = safe_str(player.get("position"))
        injury = _injury_badge(player, compact=True)
        rows.append(
            '<div style="display:flex;align-items:center;justify-content:space-between;'
            'gap:8px;padding:4px 0;border-bottom:1px solid #ffffff05;">'
            f'<span style="font-size:10px;color:#d8d8e4;font-family:\'DM Mono\',monospace;'
            f'white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">'
            f"{html.escape(safe_str(player.get('name')))}</span>"
            '<span style="display:flex;align-items:center;gap:5px;flex-shrink:0;">'
            f'<span style="font-size:8px;color:#56566a;font-family:\'DM Mono\',monospace;'
            f'letter-spacing:0.06em;text-transform:uppercase;">{html.escape(position)}</span>'
            f"{injury}</span>"
            "</div>"
        )

    st.markdown(
        '<div style="font-size:9px;color:#56566a;font-family:\'DM Mono\',monospace;'
        'letter-spacing:0.08em;text-transform:uppercase;margin:10px 0 4px;">'
        f"Roster · {len(ordered)}</div>"
        + "".join(rows),
        unsafe_allow_html=True,
    )
