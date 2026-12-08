"""Player card popup.

Dashboard layout: hero band (photo, identity, game time, line), a KPI strip,
the recent-form panel with the window switch in its header, key stats next to
the game matchup, a plain-language insight line, then the full research groups,
splits, prediction markets and books.

Colors that vary with the data (team tint, trend, risk, lean) are the only
inline values; everything else comes from the theme tokens.
"""

import html

import streamlit as st

from components.prop_card import (
    _best_take,
    _context_metrics,
    _form_group,
    _grade_tile,
    _line_card,
    _market_block,
    _render_books,
    _split_panel,
)
from config import PROP_MARKETS
from data.loaders import load_props
from utils.formatting import (
    as_list,
    coerce_float,
    fmt,
    format_game_date,
    format_time_et,
    odds,
    safe_str,
    signed,
)
from utils.player_card import close_player_card, get_request
from utils.teams import logo_url, team_color
from utils.theme import ACCENT, DANGER, INFO, MUTED, PURPLE

_ICON_PATHS = {
    "bars": '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "gauge": '<path d="M4 18a8 8 0 1 1 16 0"/><path d="M12 18l4-5"/>',
    "target": '<circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="3"/>',
    "bolt": '<path d="M13 2 4 14h6l-1 8 9-12h-6l1-8z"/>',
    "calendar": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M8 3v4M16 3v4M3 11h18"/>',
    "star": '<path d="m12 3 2.7 5.6 6.1.9-4.4 4.3 1 6.1-5.4-2.9-5.4 2.9 1-6.1L3.2 9.5l6.1-.9L12 3z"/>',
    "bulb": (
        '<path d="M9 18h6M10 21h4M12 3a6 6 0 0 0-4 10.5c.7.7 1 1.4 1 2.5h6'
        'c0-1.1.3-1.8 1-2.5A6 6 0 0 0 12 3z"/>'
    ),
    "swords": '<path d="M4 4h4l10 10v4h-4L4 8V4z"/><path d="M14 4h6v6"/><path d="M4 20l4-4"/>',
}


def _svg(name: str) -> str:
    return (
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" '
        'stroke-linecap="round" stroke-linejoin="round">'
        + _ICON_PATHS[name]
        + "</svg>"
    )


def _player_markets(sport: str, player_id: str) -> dict[str, tuple[str, dict]]:
    """Every market this player has props for today, in config order."""
    found: dict[str, tuple[str, dict]] = {}
    for market, label in PROP_MARKETS.get(sport, []):
        try:
            frame = load_props(sport, market)
        except Exception:
            continue
        if frame is None or frame.empty or "player_id" not in frame.columns:
            continue
        hit = frame[frame["player_id"].astype(str) == player_id]
        if not hit.empty:
            found[market] = (label, hit.iloc[0].to_dict())
    return found


def _panel_head(icon: str, title: str, meta: str = "") -> str:
    return (
        '<div class="ph-panel-head">'
        f'<span class="ph-panel-icon">{_svg(icon)}</span>'
        f'<span class="ph-panel-title">{html.escape(title)}</span>'
        + (f'<span class="ph-panel-meta">{html.escape(meta)}</span>' if meta else "")
        + "</div>"
    )


def _hero(row, line) -> None:
    sport = safe_str(row.get("sport")) or "NBA"
    name = html.escape(safe_str(row.get("player_name"), "Unknown"))
    team = safe_str(row.get("team_abbr")).upper()
    opponent = safe_str(row.get("opponent_abbr")).upper()
    position = safe_str(row.get("position")).upper()
    headshot = safe_str(row.get("headshot_url"))
    color = team_color(sport, team) or ACCENT
    team_logo = logo_url(sport, team)
    initials = "".join(
        part[0] for part in safe_str(row.get("player_name"), "?").split()[:2]
    ).upper()

    when = " · ".join(
        part
        for part in (
            format_game_date(row.get("game_date")),
            format_time_et(row.get("start_time_utc")),
        )
        if part
    )
    meta = " · ".join(
        part for part in (position, team, f"vs {opponent}" if opponent else "") if part
    )

    photo = (
        f'<img src="{html.escape(headshot)}" alt="" '
        f'onerror="this.style.display=\'none\'" />'
        if headshot
        else f'<span class="ph-hero-initials">{html.escape(initials)}</span>'
    )
    watermark = (
        f'<img class="ph-hero-watermark" src="{html.escape(team_logo)}" alt="" />'
        if team_logo
        else ""
    )

    st.markdown(
        f'<div class="ph-hero" style="--team:{color};">'
        + watermark
        + f'<div class="ph-hero-photo">{photo}</div>'
        '<div class="ph-hero-id">'
        f'<div class="ph-hero-name">{name}</div>'
        f'<div class="ph-hero-meta">{html.escape(meta)}</div>'
        f'<div class="ph-hero-when">{_svg("calendar")}'
        f"<span>{html.escape(when)}</span></div>"
        "</div>"
        '<div class="ph-hero-line">' + _line_card(row, line) + "</div>"
        "</div>",
        unsafe_allow_html=True,
    )


def _kpi(icon: str, label: str, value: str, sub: str = "", color: str = ACCENT) -> str:
    sub_html = f'<div class="ph-kpi-sub">{html.escape(sub)}</div>' if sub else ""
    return (
        '<div class="ph-kpi">'
        '<div class="ph-kpi-head">'
        f'<span class="ph-kpi-icon" style="color:{color};">{_svg(icon)}</span>'
        f'<span class="ph-kpi-label">{html.escape(label)}</span>'
        "</div>"
        f'<div class="ph-kpi-value">{html.escape(value)}</div>'
        + sub_html
        + "</div>"
    )


def _kpi_strip(row, line) -> str:
    tiles: list[str] = []

    season = coerce_float(row.get("season_avg"))
    l10 = coerce_float(row.get("l10_avg"))
    if season is not None:
        tiles.append(
            _kpi(
                "bars",
                "Season average",
                f"{season:.1f}",
                f"L10 {l10:.1f}" if l10 is not None else "",
                ACCENT,
            )
        )

    minutes = coerce_float(row.get("min_l5"))
    risk = safe_str(row.get("minute_risk")).upper()
    if minutes is not None:
        color = DANGER if risk == "HIGH" else ACCENT if risk == "MEDIUM" else INFO
        tiles.append(
            _kpi(
                "clock",
                "Minutes L5",
                f"{minutes:.1f}",
                f"{risk.title()} risk" if risk else "last 5",
                color,
            )
        )
    else:
        snap = coerce_float(row.get("snap_pct_l5"))
        role_risk = safe_str(row.get("role_risk")).upper()
        if snap is not None:
            color = (
                DANGER
                if role_risk == "HIGH"
                else ACCENT
                if role_risk == "MEDIUM"
                else INFO
            )
            tiles.append(
                _kpi(
                    "clock",
                    "Snap share L5",
                    f"{snap * 100:.0f}%",
                    f"{role_risk.title()} risk" if role_risk else "last 5",
                    color,
                )
            )

    usage = coerce_float(row.get("usage_pct"))
    if usage is not None:
        tiles.append(_kpi("gauge", "Usage rate", f"{usage:.1f}%", "season", PURPLE))
    else:
        per_snap = coerce_float(row.get("stat_per_snap"))
        if per_snap is not None:
            tiles.append(_kpi("gauge", "Per snap", f"{per_snap:.2f}", "season", PURPLE))

    hits = int(coerce_float(row.get("over_hits_season"), 0) or 0)
    decided = int(coerce_float(row.get("decided_season"), 0) or 0)
    model = coerce_float(row.get("normal_over_prob"))
    if decided:
        tiles.append(
            _kpi(
                "target",
                "Over hit rate",
                f"{hits}/{decided}",
                f"model {model * 100:.0f}%" if model is not None else "season",
                INFO,
            )
        )

    best = _best_take(row)
    if best is not None:
        source, take, _edge = best
        color = ACCENT if take == "TAKE OVER" else INFO if take == "TAKE UNDER" else MUTED
        tiles.append(
            _kpi(
                "bolt",
                "Market lean",
                "Over" if take == "TAKE OVER" else "Under",
                f"{source} lean",
                color,
            )
        )
    else:
        tiles.append(_kpi("bolt", "Market lean", "Even", "no lean", MUTED))

    return '<div class="ph-kpis">' + "".join(tiles) + "</div>"


def _key_stats(rows: dict[str, tuple[str, dict]], current: str) -> str:
    order = [current] + [market for market in rows if market != current]
    items = []
    for market in order[:4]:
        label, row = rows[market]
        line = coerce_float(row.get("line"))
        price = odds(row.get("over_best_odds"))
        sub = f"Over ({price})" if price != "—" else ""
        tone = " ph-mini--current" if market == current else ""
        items.append(
            f'<div class="ph-mini{tone}">'
            f'<div class="ph-mini-label">{html.escape(label)}</div>'
            f'<div class="ph-mini-value">{fmt(line)}</div>'
            + (f'<div class="ph-mini-sub">{html.escape(sub)}</div>' if sub else "")
            + "</div>"
        )

    body = (
        '<div class="ph-mini-grid">' + "".join(items[:4]) + "</div>"
        if items
        else '<div class="ph-panel-note">No other markets published for this player today.</div>'
    )
    return (
        '<div class="ph-panel">'
        + _panel_head("star", "Key stats", "other markets" if items else "")
        + body
        + "</div>"
    )


def _matchup_panel(row) -> str:
    sport = safe_str(row.get("sport")) or "NBA"
    team = safe_str(row.get("team_abbr")).upper()
    opponent = safe_str(row.get("opponent_abbr")).upper()
    team_logo = logo_url(sport, team)
    opp_logo = logo_url(sport, opponent)

    def side(abbr: str, logo: str) -> str:
        img = (
            f'<img class="ph-vs-logo" src="{html.escape(logo)}" alt="" />'
            if logo
            else '<span class="ph-vs-logo ph-vs-logo--empty"></span>'
        )
        return (
            '<div class="ph-vs-team">'
            + img
            + f'<span class="ph-vs-abbr">{html.escape(abbr)}</span>'
            + "</div>"
        )

    spread = coerce_float(row.get("game_spread"))
    total = coerce_float(row.get("game_total"))
    line_bits = []
    if spread is not None:
        line_bits.append(f"Game spread {signed(spread, 1)}")
    if total is not None:
        line_bits.append(f"Total {fmt(total)}")

    line_row = (
        '<div class="ph-vs-line">'
        + "".join(f"<span>{html.escape(bit)}</span>" for bit in line_bits)
        + "</div>"
        if line_bits
        else ""
    )

    return (
        '<div class="ph-panel">'
        + _panel_head("swords", "Game matchup")
        + '<div class="ph-vs-wrap">'
        '<div class="ph-vs">'
        + side(team, team_logo)
        + '<span class="ph-vs-badge">VS</span>'
        + side(opponent, opp_logo)
        + "</div>"
        + _grade_tile(row)
        + "</div>"
        + line_row
        + "</div>"
    )


def _insight_text(row, line) -> str:
    bits: list[str] = []
    exp_td = coerce_float(row.get("exp_td_pg"))
    l5 = coerce_float(row.get("l5_avg"))
    l10 = coerce_float(row.get("l10_avg"))

    if exp_td is not None:
        series = [coerce_float(value) for value in as_list(row.get("recent_values"))]
        series = [value for value in series if value is not None]
        if series and line is not None:
            hits = sum(1 for value in series if value > line)
            bits.append(f"Scored in {hits} of the last {len(series)} games")
        prob = coerce_float(row.get("td_prob"))
        if prob is not None:
            bits.append(f"{prob * 100:.0f}% model chance of a touchdown")
    elif l5 is not None and l10 is not None:
        if line is not None:
            bits.append(
                f"Averaging {l5:.1f} over the last 5 and {l10:.1f} over 10 "
                f"against a {fmt(line)} line"
            )
        else:
            bits.append(f"Averaging {l5:.1f} over the last 5 and {l10:.1f} over 10")

    hits = int(coerce_float(row.get("over_hits_season"), 0) or 0)
    decided = int(coerce_float(row.get("decided_season"), 0) or 0)
    if decided:
        noun = "games with a touchdown" if exp_td is not None else "games over"
        bits.append(f"{hits} of {decided} {noun} this season")

    text = "; ".join(bits) + "." if bits else ""

    context: list[str] = []
    minutes = coerce_float(row.get("min_l5"))
    risk = safe_str(row.get("minute_risk")).upper()
    if minutes is not None:
        context.append(
            f"Minutes {minutes:.1f}" + (f" ({risk.lower()} risk)" if risk else "")
        )
    if exp_td is not None:
        context.append(f"expects {exp_td:.2f} touchdowns per game")
    if context:
        text += " " + ", ".join(context) + "."
    return text.strip()


def _insights_panel(row, line) -> str:
    text = _insight_text(row, line)
    if not text:
        return ""

    best = _best_take(row)
    pill = ""
    if best is not None:
        source, take, _edge = best
        label = "Over lean" if take == "TAKE OVER" else "Under lean" if take == "TAKE UNDER" else "Even"
        color = ACCENT if take == "TAKE OVER" else INFO if take == "TAKE UNDER" else MUTED
        pill = (
            f'<span class="ph-insight-pill" style="color:{color};'
            f'background:{color}18;border:1px solid {color}55;">'
            f"{html.escape(label)} · {html.escape(source)}</span>"
        )

    return (
        '<div class="ph-panel ph-insight">'
        f'<span class="ph-insight-icon">{_svg("bulb")}</span>'
        '<div class="ph-insight-body">'
        '<div class="ph-panel-title">Prop insight</div>'
        f'<div class="ph-insight-text">{html.escape(text)}</div>'
        "</div>"
        + pill
        + "</div>"
    )


@st.dialog("Player card", width="medium", on_dismiss=close_player_card)
def _player_card(request: dict) -> None:
    sport = safe_str(request.get("sport"), "NBA")
    player_id = safe_str(request.get("player_id"))

    rows = _player_markets(sport, player_id)
    if not rows:
        st.info("No props have been published for this player today.")
        return

    requested = safe_str(request.get("market"))
    labels = [label for label, _ in rows.values()]
    default_index = list(rows).index(requested) if requested in rows else 0

    choice = st.selectbox(
        "Market",
        labels,
        index=default_index,
        key=f"pc_market_{sport}_{player_id}",
        label_visibility="collapsed",
    )
    market = next(key for key, (label, _) in rows.items() if label == choice)
    _, row = rows[market]

    line = coerce_float(row.get("line"))
    trend = coerce_float(row.get("trend"), 0) or 0
    trend_color = ACCENT if trend > 0 else DANGER if trend < 0 else MUTED

    _hero(row, line)
    st.markdown(_kpi_strip(row, line), unsafe_allow_html=True)

    with st.container(key=f"pcpanel_form_{sport}_{player_id}"):
        head_l, head_r = st.columns(
            [3, 2], gap="small", vertical_alignment="center"
        )
        with head_l:
            st.markdown(
                _panel_head("bars", "Recent form"), unsafe_allow_html=True
            )
        with head_r:
            window = st.segmented_control(
                "Window",
                ["L5", "L10"],
                default="L5",
                key=f"pc_window_{sport}_{player_id}",
                label_visibility="collapsed",
                width="stretch",
            )
        window = window or "L5"
        limit = 10 if window == "L10" else 5

        values = as_list(row.get("recent_values"))[:limit]
        labels_ = as_list(row.get("recent_labels"))[:limit]
        st.markdown(
            _form_group(
                row,
                line,
                trend,
                values,
                labels_,
                trend_color,
                window=window,
                limit=limit,
                height=150,
                box=False,
            ),
            unsafe_allow_html=True,
        )

    left, right = st.columns(2, gap="small")
    with left:
        st.markdown(_key_stats(rows, market), unsafe_allow_html=True)
    with right:
        st.markdown(_matchup_panel(row), unsafe_allow_html=True)

    st.markdown(_insights_panel(row, line), unsafe_allow_html=True)

    context = _context_metrics(
        row, include_role=False, include_tile=False, include_spread=False
    )
    if context:
        st.markdown(context, unsafe_allow_html=True)

    splits = _split_panel(row, line)
    if splits:
        st.markdown(splits, unsafe_allow_html=True)

    st.markdown(
        '<div class="ph-prop-markets">'
        + _market_block(row, "kalshi", "Kalshi")
        + _market_block(row, "polymarket", "Polymarket")
        + "</div>",
        unsafe_allow_html=True,
    )
    st.markdown(_render_books(row), unsafe_allow_html=True)

    if st.button(
        "Close",
        key=f"pc_close_{sport}_{player_id}",
        use_container_width=True,
    ):
        close_player_card()
        st.rerun()


def maybe_render_player_card() -> None:
    """Called by app.py after the page renders; reopens on every rerun."""
    request = get_request()
    if request:
        _player_card(request)
