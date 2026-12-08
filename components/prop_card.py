"""Player prop card + the research builders used by the player popup.

The list card is deliberately minimal: identity, the market lean, a sparkline,
the line with best books and a button that opens the full player card. The
research readouts (grouped, label-over-value) live in the popup only.
"""

import html

import streamlit as st

from data.loaders import load_splits
from utils.books import book_badge, book_label
from utils.formatting import (
    as_list,
    coerce_float,
    fmt,
    odds,
    relative_age,
    safe_str,
    signed,
)
from utils.player_card import request_player_card
from utils.theme import ACCENT, DANGER, DIM, INFO, MUTED, TEXT

_LEAN_LABELS = {"TAKE OVER": "Over lean", "TAKE UNDER": "Under lean", "PASS": "Even"}
_LEAN_COLORS = {"TAKE OVER": ACCENT, "TAKE UNDER": INFO, "PASS": MUTED}

# Bigger is better: rank 1 in DvP means the defense allows the most.
_GRADE_COLORS = {
    "A+": ACCENT,
    "A": ACCENT,
    "B+": INFO,
    "B": INFO,
    "C+": MUTED,
    "C": MUTED,
    "D": DANGER,
    "F": DANGER,
}

# Ring fill for the matchup tile: how much of the grade arc to draw.
_GRADE_SCORE = {
    "A+": 1.0,
    "A": 0.92,
    "B+": 0.82,
    "B": 0.72,
    "C+": 0.6,
    "C": 0.5,
    "D": 0.3,
    "F": 0.14,
}

_KALSHI_ICON = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
    'stroke-linecap="round" stroke-linejoin="round"><path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/></svg>'
)

_POLY_ICON = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
    'stroke-linecap="round" stroke-linejoin="round"><path d="m12 3 9 5-9 5-9-5 9-5z"/>'
    '<path d="m3 13 9 5 9-5M3 18l9 5 9-5"/></svg>'
)

_SPLIT_ICON_PATHS = {
    "bars": '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
    "house": '<path d="M4 11.5 12 4l8 7.5V20h-5.5v-6h-5v6H4z"/>',
    "plane": '<path d="M2.5 12.5 21 4l-8.5 18.5-2.5-8-7.5-2z"/>',
    "target": '<circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="3"/>',
    "repeat": (
        '<path d="M17 3l3 3-3 3"/><path d="M20 6H7a4 4 0 0 0-4 4"/>'
        '<path d="M7 21l-3-3 3-3"/><path d="M4 18h13a4 4 0 0 0 4-4"/>'
    ),
    "moon": '<path d="M20.5 14.5A8.5 8.5 0 1 1 9.5 3.5a7 7 0 0 0 11 11z"/>',
    "sun": (
        '<circle cx="12" cy="12" r="4"/>'
        '<path d="M12 2v2M12 20v2M2 12h2M20 12h2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4'
        'M19.1 4.9l-1.4 1.4M6.3 17.7l-1.4 1.4"/>'
    ),
    "dome": '<path d="M3 20V11a9 9 0 0 1 18 0v9"/><path d="M3 20h18"/>',
    "calendar": (
        '<rect x="3" y="5" width="18" height="16" rx="2"/>'
        '<path d="M8 3v4M16 3v4M3 11h18"/>'
    ),
    "bolt": '<path d="M13 2 4 14h6l-1 8 9-12h-6l1-8z"/>',
    "shield": '<path d="M12 3l7 3v6c0 4.5-3 7.5-7 9-4-1.5-7-4.5-7-9V6l7-3z"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "history": (
        '<path d="M3.5 12a8.5 8.5 0 1 0 2.6-6.1"/><path d="M3 4v5h5"/>'
        '<path d="M12 8v5l3 2"/>'
    ),
    "users": (
        '<circle cx="9" cy="8" r="3"/><path d="M3 20a6 6 0 0 1 12 0"/>'
        '<path d="M16 5.5a3 3 0 0 1 0 5"/><path d="M18 14a5 5 0 0 1 3 4.5"/>'
    ),
    "star": '<path d="m12 3 2.7 5.6 6.1.9-4.4 4.3 1 6.1-5.4-2.9-5.4 2.9 1-6.1L3.2 9.5l6.1-.9L12 3z"/>',
}

_SPLIT_ICON_KEYS = {
    "home": "house",
    "away": "plane",
    "vs_opponent": "target",
    "vs_opponent_career": "history",
    "b2b": "repeat",
    "short_week": "clock",
    "bye_return": "repeat",
    "rest_2plus": "moon",
    "three_in_four": "calendar",
    "dome": "dome",
    "outdoor": "sun",
    "divisional": "shield",
    "blowout": "bolt",
    "high_total": "bolt",
    "close": "target",
    "vs_weak_def": "shield",
    "vs_strong_def": "shield",
    "started": "clock",
}


def _split_icon(name: str) -> str:
    path = _SPLIT_ICON_PATHS.get(name, _SPLIT_ICON_PATHS["star"])
    return (
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
        'stroke-linecap="round" stroke-linejoin="round">' + path + "</svg>"
    )


def _team_line(row) -> str:
    team = html.escape(str(row.get("team_abbr") or "").upper())
    opponent = html.escape(str(row.get("opponent_abbr") or "").upper())
    position = html.escape(str(row.get("position") or "").upper())

    meta = " · ".join(part for part in (f"vs {opponent}" if opponent else "", position) if part)
    abbr = f'<span class="ph-prop-team-abbr">{team}</span>' if team else ""
    meta_html = f'<span class="ph-prop-team-meta">{meta}</span>' if meta else ""
    return abbr + (" " if abbr and meta_html else "") + meta_html


def _chip(label: str, color: str) -> str:
    return (
        '<span class="ph-prop-chip" '
        f'style="color:{color};background:{color}18;border:1px solid {color}40;">'
        f"{html.escape(label)}</span>"
    )


def _best_take(row) -> tuple[str, str, float | None] | None:
    """Most pronounced prediction-market lean for this line: (source, take, edge)."""
    best: tuple[str, str, float | None] | None = None
    for prefix, source in (("kalshi", "Kalshi"), ("polymarket", "Polymarket")):
        take = safe_str(row.get(f"{prefix}_take"), "N/A").upper()
        if take not in ("TAKE OVER", "TAKE UNDER"):
            continue
        edge_key = "edge_over" if take == "TAKE OVER" else "edge_under"
        edge = coerce_float(row.get(f"{prefix}_{edge_key}"))
        if best is None:
            best = (source, take, edge)
        elif edge is not None and (best[2] is None or edge > best[2]):
            best = (source, take, edge)
    return best


def _verdict_chip(row) -> str:
    best = _best_take(row)
    if best is None:
        return _chip("No market lean", MUTED)
    source, take, _edge = best
    return _chip(f"{source} · {_LEAN_LABELS[take]}", _LEAN_COLORS[take])


def _season_chip(row) -> str:
    season = coerce_float(row.get("season_avg"))
    if season is None:
        return ""
    return _chip(f"Season {season:.1f}", DIM)


def _minutes_chip(row) -> str:
    minutes = coerce_float(row.get("min_l5"))
    if minutes is None:
        return ""
    risk = safe_str(row.get("minute_risk")).upper()
    color = DANGER if risk == "HIGH" else ACCENT if risk == "MEDIUM" else DIM
    return _chip(f"Min {minutes:.1f}", color)


def _snap_chip(row) -> str:
    """NFL role: snap share is the minutes equivalent."""
    pct = coerce_float(row.get("snap_pct_l5"))
    if pct is None:
        return ""
    risk = safe_str(row.get("role_risk")).upper()
    color = DANGER if risk == "HIGH" else ACCENT if risk == "MEDIUM" else DIM
    return _chip(f"Snap {pct * 100:.0f}%", color)


def _td_chip(row) -> str:
    """Anytime TD: expected touchdowns and the Poisson read."""
    exp_td = coerce_float(row.get("exp_td_pg"))
    if exp_td is None:
        return ""
    prob = coerce_float(row.get("td_prob"))
    label = f"xTD {exp_td:.2f}"
    if prob is not None:
        label += f" · {prob * 100:.0f}%"
    return _chip(label, ACCENT if exp_td >= 0.7 else DIM)


def _dvp_chip(row) -> str:
    grade = safe_str(row.get("dvp_grade")).upper()
    rank = coerce_float(row.get("dvp_rank"))
    if not grade or rank is None:
        return ""
    pos = safe_str(row.get("dvp_pos")).upper()
    color = _GRADE_COLORS.get(grade, MUTED)
    return _chip(f"{pos} {grade} · #{int(rank)}", color)


def _blowout_chip(row) -> str:
    risk = safe_str(row.get("blowout_risk")).upper()
    if risk not in ("HIGH", "MEDIUM"):
        return ""
    spread = coerce_float(row.get("game_spread"))
    label = f"Blowout {risk.lower()}"
    if spread is not None:
        label += f" · {abs(spread):.1f}"
    return _chip(label, DANGER if risk == "HIGH" else ACCENT)


def _splits_for(row) -> list[dict]:
    """Split rows for this player/market from the cached split export."""
    sport = safe_str(row.get("sport")) or "NBA"
    player_id = safe_str(row.get("player_id"))
    market = safe_str(row.get("market"))
    if not player_id or not market:
        return []

    try:
        frame = load_splits(sport)
    except Exception:
        return []

    if frame is None or frame.empty or "player_id" not in frame.columns:
        return []

    subset = frame[
        (frame["player_id"].astype(str) == player_id)
        & (frame["market"].astype(str) == market)
    ]
    if subset.empty:
        return []

    if "split_order" in subset.columns:
        subset = subset.sort_values("split_order")

    return subset.to_dict("records")


def _avatar(headshot: str, initials: str) -> str:
    base = (
        '<div class="ph-prop-avatar">'
        f'<span class="ph-prop-initials">{initials}</span>'
    )
    if headshot:
        base += (
            '<img src="'
            + html.escape(headshot, quote=True)
            + '" alt="" loading="lazy" '
            "onerror=\"this.style.display='none'\" />"
        )
    return base + "</div>"


def _book_map(books) -> dict:
    """Group book rows by a case-insensitive key so SGO/Odds API casing does not duplicate a book."""
    result: dict[str, dict] = {}
    for book in as_list(books):
        if not isinstance(book, dict):
            continue
        name = str(book.get("book") or "?").strip()
        side = str(book.get("side") or "").lower()
        if side not in ("over", "under"):
            continue
        key = name.casefold()
        entry = result.get(key)
        if entry is None:
            entry = {"name": name, "over": None, "under": None}
            result[key] = entry
        elif entry["name"].islower() and not name.islower():
            entry["name"] = name
        if entry.get(side) is None:
            entry[side] = book
    return result


def _render_books(row) -> str:
    books = _book_map(row.get("books"))
    if not books:
        return '<div class="ph-prop-books-empty">No book detail available.</div>'

    def side_text(book) -> str:
        if not book:
            return "—"
        return (
            f'{html.escape(fmt(book.get("line")))} '
            f'<i>({html.escape(odds(book.get("odds")))})</i>'
        )

    items = []
    for entry in sorted(books.values(), key=lambda value: value["name"].casefold()):
        label = book_label(entry["name"])
        monogram, color = book_badge(label)
        items.append(
            '<div class="ph-prop-book">'
            '<div class="ph-prop-book-head">'
            f'<span class="ph-prop-book-badge" style="color:{color};'
            f'border-color:{color}66;background:{color}14;">{html.escape(monogram)}</span>'
            f'<span class="ph-prop-book-name">{html.escape(label)}</span>'
            "</div>"
            f'<div class="ph-prop-book-line"><span class="o">Over</span>'
            f"{side_text(entry.get('over'))}</div>"
            f'<div class="ph-prop-book-line"><span class="u">Under</span>'
            f"{side_text(entry.get('under'))}</div>"
            "</div>"
        )

    return (
        '<div class="ph-prop-books-wrap">'
        f'<div class="ph-prop-books-title">Books · {len(books)}</div>'
        f'<div class="ph-prop-books">{"".join(items)}</div>'
        "</div>"
    )


def _recent_bars(values, line) -> str:
    series = [coerce_float(value) for value in as_list(values)]
    series = [value for value in series if value is not None]
    if not series:
        return '<div class="pe-line-note">No recent games logged yet.</div>'

    series = list(reversed(series))
    ceiling = max(series + ([line] if line is not None else [0])) or 1

    bars = []
    for value in series:
        height = max(6, min(100, value / ceiling * 100))
        tone = "is-over" if line is None or value >= line else "is-under"
        bars.append(
            '<div class="ph-prop-bar-wrap">'
            f'<div class="ph-prop-bar {tone}" style="height:{height:.1f}%;" '
            f'title="{value:.1f}"></div>'
            "</div>"
        )

    return '<div class="ph-prop-bars">' + "".join(bars) + "</div>"


_MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")


def _tick(value: float) -> str:
    """Drop the decimal on whole numbers so bars read at a glance."""
    return f"{value:.1f}" if abs(value) < 10 and value != int(value) else f"{value:.0f}"


def _xlabel(label: str) -> str:
    """Split 'vs BOS Nov 12' into opponent over date, like a box score."""
    parts = label.split()
    for index, part in enumerate(parts[1:], start=1):
        if part in _MONTHS:
            return (
                html.escape(" ".join(parts[:index]))
                + "<br>"
                + html.escape(" ".join(parts[index:]))
            )
    return html.escape(label)


def render_stat_chart(
    values,
    labels,
    line,
    limit: int = 5,
    line_label: str = "avg line",
    height: int = 112,
) -> str:
    """Bar chart with the stat value on every bar plus the game/opponent below."""
    label_list = as_list(labels)
    pairs: list[tuple[float, str]] = []
    for index, value in enumerate(as_list(values)):
        number = coerce_float(value)
        if number is None:
            continue
        label = str(label_list[index]) if index < len(label_list) else ""
        pairs.append((number, label))

    pairs = pairs[:limit]
    if not pairs:
        return '<div class="pe-line-note">No recent games logged yet.</div>'

    pairs.reverse()
    scale = max([value for value, _ in pairs] + ([line] if line is not None else [0]))
    scale = scale * 1.15 if scale > 0 else 1
    bar_max = height

    columns = []
    for value, _ in pairs:
        bar_height = max(6, min(bar_max, value / scale * bar_max))
        tone = "is-over" if line is None or value >= line else "is-under"
        columns.append(
            '<div class="ph-prop-col">'
            f'<span class="ph-prop-col-val">{_tick(value)}</span>'
            f'<div class="ph-prop-col-bar {tone}" style="height:{bar_height:.1f}px;"></div>'
            "</div>"
        )

    line_html = ""
    axis_html = ""
    if line is not None and line > 0:
        offset = min(bar_max, line / scale * bar_max)
        line_html = f'<div class="ph-prop-line" style="bottom:{offset:.1f}px;"></div>'
        axis_html = (
            '<div class="ph-prop-yaxis">'
            f'<span class="ph-prop-ytick" style="bottom:{offset:.1f}px;" '
            f'title="{html.escape(line_label)} {fmt(line)}">{fmt(line)}</span>'
            '<span class="ph-prop-ytick" style="bottom:0;">0</span>'
            "</div>"
        )

    x_labels = "".join(
        f'<div class="ph-prop-xlabel">{_xlabel(label)}</div>' for _, label in pairs
    )

    return (
        '<div class="ph-prop-chart">'
        '<div class="ph-prop-chart-body">'
        + axis_html
        + f'<div class="ph-prop-plot" style="height:{bar_max + 24}px;">'
        + line_html
        + "".join(columns)
        + "</div></div>"
        '<div class="ph-prop-xaxis">' + x_labels + "</div>"
        "</div>"
    )


def _recent_chart_l5(values, labels, line, line_label: str = "avg line") -> str:
    return render_stat_chart(values, labels, line, limit=5, line_label=line_label)


def _age_chip(value) -> str:
    """Tiny 'as of 4m' stamp so stale prediction-market data is visible.

    Turns red once the snapshot is older than the reliability threshold, which
    is the signal that the poll or the export cycle has stopped.
    """
    age, stale = relative_age(value)
    if not age:
        return ""
    color = DANGER if stale else MUTED
    return (
        f'<span class="ph-prop-market-age" style="color:{color};">'
        f"{html.escape(age)} ago</span>"
    )


def _market_block(row, prefix: str, label: str) -> str:
    over = coerce_float(row.get(f"{prefix}_over_prob"))
    take = safe_str(row.get(f"{prefix}_take"), "N/A").upper()
    line = coerce_float(row.get("line"))
    book = coerce_float(row.get("book_over_prob"))

    icon = _KALSHI_ICON if prefix == "kalshi" else _POLY_ICON
    color = _LEAN_COLORS.get(take, MUTED)

    head = (
        '<div class="ph-prop-market-head">'
        f'<span class="ph-prop-market-icon">{icon}</span>'
        f'<span class="ph-prop-market-name">{label}</span>'
        f"{_age_chip(row.get(f'{prefix}_collected_at'))}"
    )
    if take in _LEAN_LABELS:
        head += _chip(_LEAN_LABELS[take], color)
    head += "</div>"

    if over is None:
        return (
            '<div class="ph-prop-market">'
            + head
            + f'<div class="ph-prop-market-empty">Not listed on {label}</div>'
            + "</div>"
        )

    over_pct = max(0, min(100, int(round(over))))
    under_pct = 100 - over_pct
    line_text = html.escape(f" {fmt(line)}") if line is not None else ""

    note = (
        f'<div class="ph-prop-market-note">Books imply {int(round(book))}%</div>'
        if book is not None
        else ""
    )

    return (
        '<div class="ph-prop-market">'
        + head
        + '<div class="ph-prop-market-lines">'
        + '<div class="ph-prop-market-row">'
        + f'<span class="ph-prop-market-side">Over{line_text}</span>'
        + f'<span class="ph-prop-market-pct">{over_pct}%</span>'
        + "</div>"
        + '<div class="ph-prop-meter">'
        + f'<div class="ph-prop-meter-fill" style="width:{over_pct}%;'
        + f'background:linear-gradient(90deg,{color}88,{color});'
        + f'box-shadow:0 0 8px {color}66;"></div>'
        + "</div>"
        + '<div class="ph-prop-market-row">'
        + f'<span class="ph-prop-market-side">Under{line_text}</span>'
        + f'<span class="ph-prop-market-pct">{under_pct}%</span>'
        + "</div>"
        + "</div>"
        + note
        + "</div>"
    )


def _metric(label: str, value: str, color: str = TEXT, sub: str = "") -> str:
    """Boxed metric tile. Trend cards still render these; the popup uses _stat."""
    sub_html = f'<div class="ph-prop-metric-sub">{sub}</div>' if sub else ""
    value_html = (
        f'<div class="ph-prop-metric-value">{value}</div>'
        if color == TEXT
        else f'<div class="ph-prop-metric-value" style="color:{color};">{value}</div>'
    )
    return (
        '<div class="ph-prop-metric">'
        + value_html
        + f'<div class="ph-prop-metric-label">{label}</div>'
        + sub_html
        + "</div>"
    )


def _summary(row, name: str, initials: str, headshot: str, line, recent_values) -> str:
    over_best = (
        f'O {fmt(row.get("over_best_line"))} ({odds(row.get("over_best_odds"))}) · '
        f'{html.escape(str(row.get("over_best_book") or "—"))}'
    )
    under_best = (
        f'U {fmt(row.get("under_best_line"))} ({odds(row.get("under_best_odds"))}) · '
        f'{html.escape(str(row.get("under_best_book") or "—"))}'
    )

    recent_html = ""
    if any(coerce_float(value) is not None for value in as_list(recent_values)):
        recent_html = (
            '<div class="ph-prop-form">'
            '<div class="ph-prop-form-title">Recent form</div>'
            + _recent_bars(recent_values, line)
            + "</div>"
        )

    return (
        '<div class="ph-prop-summary">'
        '<div class="ph-prop-avatar-cell">'
        + _avatar(headshot, initials)
        + "</div>"
        '<div class="ph-prop-ident">'
        f'<div class="ph-prop-name">{name}</div>'
        f'<div class="ph-prop-team">{_team_line(row)}</div>'
        '<div class="ph-prop-chips">'
        + _verdict_chip(row)
        + _season_chip(row)
        + _minutes_chip(row)
        + _snap_chip(row)
        + _td_chip(row)
        + _dvp_chip(row)
        + _blowout_chip(row)
        + "</div>"
        "</div>"
        + recent_html
        + '<div class="ph-prop-linebox">'
        '<div class="ph-prop-line-label">Avg line</div>'
        f'<div class="ph-prop-line-value">{fmt(line)}</div>'
        f'<div class="ph-prop-bookline">{over_best}</div>'
        f'<div class="ph-prop-bookline">{under_best}</div>'
        "</div>"
        "</div>"
    )


# --- Player popup research builders -----------------------------------------
# Readouts are label-over-value text inside topic boxes, not individual tiles.


def _risk_value_color(risk: str) -> str:
    """Readout value tone: only medium/high risk gets color, low stays neutral."""
    return DANGER if risk == "HIGH" else ACCENT if risk == "MEDIUM" else TEXT


def _stat(label: str, value: str, sub: str = "", color: str = TEXT) -> str:
    style = f' style="color:{color};"' if color != TEXT else ""
    sub_html = f'<div class="ph-readout-sub">{sub}</div>' if sub else ""
    return (
        '<div class="ph-readout">'
        f'<div class="ph-readout-label">{label}</div>'
        f'<div class="ph-readout-value"{style}>{value}</div>'
        + sub_html
        + "</div>"
    )


def _group(
    title: str,
    items,
    meta: str = "",
    note: str = "",
    tile: str = "",
    wide: bool = False,
) -> str:
    """A bordered box holding related readouts under one plain-language title."""
    items = [item for item in items if item]
    if not items and not tile:
        return ""

    head = (
        '<div class="ph-group-head">'
        f'<span class="ph-group-title">{html.escape(title)}</span>'
        + (f'<span class="ph-group-meta">{html.escape(meta)}</span>' if meta else "")
        + "</div>"
    )
    grid = ""
    if items:
        grid = (
            '<div class="ph-group-grid" '
            'style="grid-template-columns:repeat(auto-fit, minmax(120px, 1fr));">'
            + "".join(items)
            + "</div>"
        )
    note_html = f'<div class="ph-group-note">{note}</div>' if note else ""

    wide_class = " ph-group--wide" if wide else ""
    if tile:
        return (
            f'<div class="ph-group ph-group--tile{wide_class}">'
            '<div class="ph-group-main">'
            + head
            + grid
            + note_html
            + "</div>"
            + tile
            + "</div>"
        )
    return f'<div class="ph-group{wide_class}">' + head + grid + note_html + "</div>"


def _groups_wrap(groups) -> str:
    blocks = [block for block in groups if block]
    if not blocks:
        return ""
    return '<div class="ph-groups">' + "".join(blocks) + "</div>"


def _line_card(row, line) -> str:
    """Line, then each side spelled out with its odds and full book name."""
    sides = []
    for prefix, side in (("over", "Over"), ("under", "Under")):
        book = safe_str(row.get(f"{prefix}_best_book"))
        price = odds(row.get(f"{prefix}_best_odds"))
        best_line = coerce_float(row.get(f"{prefix}_best_line"))

        label = side
        if best_line is not None and line is not None and abs(best_line - line) > 0.01:
            label += f" {fmt(best_line)}"

        bits = [f'<span class="ph-line-card-side is-{prefix}">{html.escape(label)}</span>']
        if price != "—":
            bits.append(f'<span class="ph-line-card-price">({html.escape(price)})</span>')
        if book:
            bits.append(f'<span class="ph-line-card-book">{html.escape(book)}</span>')
        sides.append('<div class="ph-line-card-row">' + "".join(bits) + "</div>")

    return (
        '<div class="ph-line-card">'
        '<div class="ph-line-card-label">Line</div>'
        f'<div class="ph-line-card-value">{fmt(line)}</div>'
        '<div class="ph-line-card-sides">'
        + "".join(sides)
        + "</div></div>"
    )


def _grade_tile(row) -> str:
    """Square matchup tile: grade letter on a ring plus the position rank."""
    grade = safe_str(row.get("dvp_grade")).upper()
    rank = coerce_float(row.get("dvp_rank"))
    if not grade and rank is None:
        return ""

    color = _GRADE_COLORS.get(grade, MUTED)
    fraction = _GRADE_SCORE.get(grade, 0.5)
    radius = 19.0
    circumference = 2 * 3.14159265 * radius
    dash = circumference * fraction

    letter = grade or (f"#{int(rank)}" if rank is not None else "—")
    teams = coerce_float(row.get("dvp_teams"))
    sub = ""
    if rank is not None:
        sub = f"#{int(rank)}" + (f" of {int(teams)}" if teams else "")

    return (
        '<div class="ph-grade-tile">'
        '<div class="ph-grade-ring">'
        '<svg viewBox="0 0 46 46" aria-hidden="true">'
        '<circle cx="23" cy="23" r="19" fill="none" stroke="#ffffff14" stroke-width="3"></circle>'
        f'<circle cx="23" cy="23" r="19" fill="none" stroke="{color}" stroke-width="3" '
        f'stroke-linecap="round" stroke-dasharray="{dash:.1f} {circumference:.1f}" '
        'transform="rotate(-90 23 23)"></circle>'
        "</svg>"
        f'<span class="ph-grade-letter" style="color:{color};">{html.escape(letter)}</span>'
        "</div>"
        '<span class="ph-grade-caption">DvP rank</span>'
        + (f'<span class="ph-grade-sub">{html.escape(sub)}</span>' if sub else "")
        + "</div>"
    )


def _form_group(
    row,
    line,
    trend: float,
    values,
    labels,
    trend_color: str,
    window: str = "L5",
    limit: int = 5,
    height: int = 112,
    box: bool = True,
) -> str:
    """Chart plus the season/L-window numbers, readouts not tiles.

    ``box=False`` returns the inner content only, so the popup can drop it into
    its own panel with the window control in the panel header.
    """
    series = [coerce_float(value) for value in as_list(values)]
    series = [value for value in series if value is not None][:limit]

    hits_season = int(coerce_float(row.get("over_hits_season"), 0) or 0)
    decided_season = int(coerce_float(row.get("decided_season"), 0) or 0)
    model_prob = coerce_float(row.get("normal_over_prob"))

    over_value = f"{hits_season}/{decided_season}" if decided_season else "—"
    over_sub = (
        f"model {model_prob * 100:.0f}%" if model_prob is not None else "hit rate"
    )

    stats = [
        _stat("L5 average", fmt(row.get("l5_avg"), default="0.0")),
        _stat("L10 average", fmt(row.get("l10_avg"), default="0.0")),
        _stat("Trend", signed(trend, 2, default="0.00"), "L5 minus L10", trend_color),
    ]
    if box:
        stats += [
            _stat("Season average", fmt(row.get("season_avg"), default="—")),
            _stat("Season over", over_value, over_sub),
        ]

    if series:
        decided = [value for value in series if line is None or value != line]
        if line is not None and decided:
            hits = sum(1 for value in decided if value > line)
            rate = hits / len(decided)
            color = ACCENT if rate >= 0.6 else DANGER if rate <= 0.4 else TEXT
            stats.append(
                _stat(f"Over {window}", f"{hits}/{len(decided)}", "against the line", color)
            )
        ordered = sorted(series)
        middle = len(ordered) // 2
        median = (
            ordered[middle]
            if len(ordered) % 2
            else (ordered[middle - 1] + ordered[middle]) / 2
        )
        stats += [
            _stat("Median game", f"{median:.1f}", f"last {len(series)}"),
            _stat("Low to high", f"{ordered[0]:.0f}–{ordered[-1]:.0f}", f"last {len(series)}"),
        ]

    chart = render_stat_chart(
        values, labels, line, limit=limit, line_label="line", height=height
    )
    meta = f"{window} · {len(series)} games" if series else window

    body = (
        chart
        + '<div class="ph-group-grid ph-group-grid--chart">'
        + "".join(stats)
        + "</div>"
    )
    if not box:
        return '<div class="ph-form-body">' + body + "</div>"
    return (
        '<div class="ph-group">'
        '<div class="ph-group-head">'
        '<span class="ph-group-title">Recent form</span>'
        f'<span class="ph-group-meta">{html.escape(meta)}</span>'
        "</div>" + body + "</div>"
    )


def _split_icon_name(split: dict) -> str:
    return _SPLIT_ICON_KEYS.get(safe_str(split.get("split_key")), "star")


def _split_ratio(values: list[float], line) -> tuple[int, int, int]:
    decided = [value for value in values if value != line]
    over = sum(1 for value in decided if value > line)
    return over, len(decided) - over, len(decided)


def _split_avg_bits(split: dict, values: list[float], line) -> list[str]:
    bits: list[str] = []
    average = coerce_float(split.get("avg_value"))
    if average is not None:
        bits.append(f"Avg {average:.1f}")
        if line is not None:
            bits.append(f"{average - line:+.1f}")
    n_games = coerce_float(split.get("n_games"))
    if n_games is not None and int(n_games) > len(values):
        bits.append(f"n {int(n_games)}")
    return bits


def _split_row(split: dict, line) -> str:
    values = [coerce_float(value) for value in as_list(split.get("split_values"))]
    values = [value for value in values if value is not None]
    if not values:
        return ""

    label = safe_str(split.get("split_label")) or safe_str(split.get("split_key"))
    pills = ""
    if line is not None:
        over, under, decided = _split_ratio(values, line)
        if decided:
            pills = (
                f'<span class="ph-split-pill is-over"><b>O</b>{over}/{decided}</span>'
                f'<span class="ph-split-pill is-under"><b>U</b>{under}/{decided}</span>'
            )

    return (
        '<div class="ph-split-row">'
        f'<span class="ph-split-icon">{_split_icon(_split_icon_name(split))}</span>'
        '<div class="ph-split-body">'
        f'<div class="ph-split-label">{html.escape(label)}</div>'
        f'<div class="ph-split-sub">{html.escape(" · ".join(_split_avg_bits(split, values, line)))}</div>'
        "</div>"
        + (f'<div class="ph-split-pills">{pills}</div>' if pills else "")
        + "</div>"
    )


def _mate_card(split: dict, line) -> str:
    values = [coerce_float(value) for value in as_list(split.get("split_values"))]
    values = [value for value in values if value is not None]
    if not values:
        return ""

    label = safe_str(split.get("split_label")) or safe_str(split.get("split_key"))
    average = coerce_float(split.get("avg_value"))

    tone = "is-even"
    if line is not None:
        over, under, decided = _split_ratio(values, line)
        if decided:
            rate = over / decided
            tone = "is-over" if rate >= 0.6 else "is-under" if rate <= 0.4 else "is-even"
            value = f"{over}/{decided}"
        else:
            value = fmt(average)
    else:
        value = fmt(average)

    return (
        '<div class="ph-mate">'
        f'<div class="ph-mate-label">{html.escape(label)}</div>'
        f'<div class="ph-mate-value {tone}">{html.escape(value)}</div>'
        f'<div class="ph-mate-sub">{html.escape(" · ".join(_split_avg_bits(split, values, line)))}</div>'
        "</div>"
    )


def _split_head(icon: str, title: str, sub: str, line) -> str:
    meta = f"Line {fmt(line)}" if line is not None else ""
    return (
        '<div class="ph-panel-head">'
        f'<span class="ph-panel-icon">{_split_icon(icon)}</span>'
        '<div class="ph-panel-head-text">'
        f'<span class="ph-panel-title">{html.escape(title)}</span>'
        f'<span class="ph-panel-sub">{html.escape(sub)}</span>'
        "</div>"
        + (f'<span class="ph-panel-meta">{html.escape(meta)}</span>' if meta else "")
        + "</div>"
    )


def _split_panel(row, line) -> str:
    splits = _splits_for(row)
    if not splits:
        return ""

    situation: list[dict] = []
    teammates: list[dict] = []
    for split in splits:
        group = safe_str(split.get("split_group")) or "situation"
        if group == "teammate":
            teammates.append(split)
        else:
            situation.append(split)

    panels = []

    rows = [item for item in (_split_row(split, line) for split in situation) if item]
    if rows:
        panels.append(
            '<div class="ph-panel ph-split-panel">'
            + _split_head("bars", "Splits", "Over vs line", line)
            + '<div class="ph-split-list">'
            + "".join(rows)
            + "</div>"
            + '<div class="ph-panel-foot">O/U uses the most recent 10 games; avg and n '
            "use the full split sample.</div>"
            + "</div>"
        )

    cards = [item for item in (_mate_card(split, line) for split in teammates) if item]
    if cards:
        panels.append(
            '<div class="ph-panel ph-split-panel">'
            + _split_head("users", "With / without teammates", "Avg vs line", line)
            + '<div class="ph-mate-grid">'
            + "".join(cards)
            + "</div>"
            + '<div class="ph-panel-foot">Only games with the teammate on the active '
            "list count; absences are box-score DNPs.</div>"
            + "</div>"
        )

    return _groups_wrap(panels)


def _context_metrics(
    row,
    include_role: bool = True,
    include_tile: bool = True,
    include_spread: bool = True,
) -> str:
    """Playing time, matchup, game script and rate profile, grouped by topic."""
    role: list[str] = []
    matchup: list[str] = []
    script: list[str] = []
    rate: list[str] = []

    minutes = coerce_float(row.get("min_l5"))
    if minutes is not None:
        role.append(
            _stat("Minutes L5", f"{minutes:.1f}", f"L10 {fmt(row.get('min_l10'))}")
        )

    std = coerce_float(row.get("min_std_l10"))
    if std is not None:
        role.append(
            _stat(
                "Minutes spread",
                f"±{std:.1f}",
                f"{fmt(row.get('min_low_l10'))}–{fmt(row.get('min_high_l10'))}",
            )
        )

    needed = coerce_float(row.get("minutes_for_line"))
    if needed is not None:
        risk = safe_str(row.get("minute_risk")).upper()
        role.append(
            _stat(
                "Minutes for line",
                f"{needed:.1f}",
                f"{risk.title()} risk" if risk else "",
                _risk_value_color(risk),
            )
        )

    snap_pct = coerce_float(row.get("snap_pct_l5"))
    if snap_pct is not None:
        l10 = coerce_float(row.get("snap_pct_l10"))
        role.append(
            _stat(
                "Snap share L5",
                f"{snap_pct * 100:.0f}%",
                f"L10 {l10 * 100:.0f}%" if l10 is not None else "",
            )
        )

    snap_std = coerce_float(row.get("snap_pct_std_l10"))
    if snap_std is not None:
        low = coerce_float(row.get("snap_pct_low_l10"))
        high = coerce_float(row.get("snap_pct_high_l10"))
        sub = (
            f"{low * 100:.0f}–{high * 100:.0f}%"
            if low is not None and high is not None
            else "L10"
        )
        role.append(_stat("Snap range", f"±{snap_std * 100:.0f}%", sub))

    snaps_needed = coerce_float(row.get("snaps_for_line"))
    if snaps_needed is not None:
        risk = safe_str(row.get("role_risk")).upper()
        role.append(
            _stat(
                "Snaps for line",
                f"{snaps_needed:.0f}",
                f"{risk.title()} risk" if risk else "",
                _risk_value_color(risk),
            )
        )

    pos = safe_str(row.get("dvp_pos")).upper()
    allowed = coerce_float(row.get("dvp_allowed_pg"))
    if allowed is not None:
        # Goalie saves scale with the opponent's shot volume, not with what a
        # position group is "allowed", so label that matchup separately.
        if safe_str(row.get("market")).lower() in ("total_saves", "goalie_saves"):
            matchup.append(_stat("Opponent shots", fmt(allowed), "per game"))
        else:
            matchup.append(
                _stat(
                    f"Allows to {html.escape(pos)}" if pos else "Allows to position",
                    fmt(allowed),
                    "per game",
                )
            )

    cov_ypt = coerce_float(row.get("cov_yds_per_target"))
    if cov_ypt is not None:
        cov_rank = coerce_float(row.get("cov_rank"))
        cov_teams = coerce_float(row.get("cov_teams"))
        sub = "allowed per target"
        if cov_rank is not None:
            sub = f"rank #{int(cov_rank)}"
            if cov_teams is not None:
                sub += f" of {int(cov_teams)}"
        matchup.append(_stat("Coverage yards per target", f"{cov_ypt:.1f}", sub))

    blitz = coerce_float(row.get("blitz_rate"))
    if blitz is not None:
        matchup.append(_stat("Blitz rate faced", f"{blitz * 100:.0f}%", "of dropbacks"))

    box = coerce_float(row.get("avg_defense_box"))
    if box is not None:
        heavy = coerce_float(row.get("heavy_box_rate"))
        sub = f"{heavy * 100:.0f}% with 8 or more" if heavy is not None else "defenders"
        matchup.append(_stat("Defenders in box", f"{box:.1f}", sub))

    sep = coerce_float(row.get("separation"))
    if sep is not None:
        cushion = coerce_float(row.get("cushion"))
        matchup.append(
            _stat(
                "Separation",
                f"{sep:.1f} yd",
                f"cushion {cushion:.1f} yd" if cushion is not None else "",
            )
        )

    spread = coerce_float(row.get("game_spread"))
    risk = safe_str(row.get("blowout_risk")).upper()
    if spread is not None and include_spread:
        script.append(_stat("Game spread", signed(spread, 1), "from the line"))
    if risk:
        script.append(
            _stat(
                "Blowout risk",
                risk.title(),
                f"spread {abs(spread):.1f}" if spread is not None else "game script",
                DANGER if risk == "HIGH" else ACCENT if risk == "MEDIUM" else TEXT,
            )
        )

    exp_td = coerce_float(row.get("exp_td_pg"))
    if exp_td is not None:
        actual = coerce_float(row.get("actual_tds"))
        gp = coerce_float(row.get("td_gp"))
        sub = "per game"
        if actual is not None:
            sub = f"{actual:.0f} scored"
            if gp is not None:
                sub += f" in {int(gp)} games"
        script.append(_stat("Expected touchdowns", f"{exp_td:.2f}", sub))

    td_prob = coerce_float(row.get("td_prob"))
    if td_prob is not None:
        script.append(_stat("TD probability", f"{td_prob * 100:.0f}%", "Poisson model"))

    rz = coerce_float(row.get("rz_touches_pg"))
    if rz is not None:
        share = coerce_float(row.get("rz_share"))
        script.append(
            _stat(
                "Red-zone touches",
                f"{rz:.1f}/g",
                f"{share * 100:.0f}% of team" if share is not None else "inside the 20",
            )
        )

    inside10 = coerce_float(row.get("inside10_touches_pg"))
    if inside10 is not None:
        script.append(_stat("Touches inside the 10", f"{inside10:.1f}/g", ""))

    per36 = coerce_float(row.get("per36"))
    if per36 is not None:
        rate.append(_stat("Per 36 minutes", f"{per36:.1f}", "this market"))

    per100 = coerce_float(row.get("per100"))
    if per100 is not None:
        rate.append(_stat("Per 100 possessions", f"{per100:.1f}", "this market"))

    usage = coerce_float(row.get("usage_pct"))
    if usage is not None:
        rate.append(_stat("Usage rate", f"{usage:.1f}%", "season share"))

    per_opp = coerce_float(row.get("stat_per_opp"))
    if per_opp is not None:
        rate.append(_stat("Per opportunity", f"{per_opp:.2f}", "this market"))

    per_snap = coerce_float(row.get("stat_per_snap"))
    if per_snap is not None:
        rate.append(_stat("Per snap", f"{per_snap:.2f}", "season"))

    median = coerce_float(row.get("median_value"))
    if median is not None:
        rate.append(_stat("Season median", f"{median:.1f}", ""))

    p10 = coerce_float(row.get("p10_value"))
    p90 = coerce_float(row.get("p90_value"))
    if p10 is not None and p90 is not None:
        rate.append(_stat("Typical range", f"{p10:.0f}–{p90:.0f}", "10th–90th percentile"))

    if not role and not matchup and not script and not rate:
        return ""

    role_title = "Snap share & role" if minutes is None else "Minutes & role"
    groups = []
    if include_role:
        groups.append(_group(role_title, role))
    groups += [
        _group("Matchup", matchup, tile=_grade_tile(row) if include_tile else ""),
        _group("Game script", script),
        _group("Rate profile", rate, wide=True),
    ]
    return _groups_wrap(groups)


def render_prop_card(row) -> None:
    """Minimal list card: identity, market lean, line, then the player popup."""
    name = html.escape(str(row.get("player_name") or "Unknown"))
    headshot = str(row.get("headshot_url") or "").strip()
    initials = "".join(part[0] for part in str(row.get("player_name") or "?").split()[:2]).upper()
    line = coerce_float(row.get("line"))
    recent_values = as_list(row.get("recent_values"))

    st.markdown(
        '<div class="ph-prop-card">'
        + _summary(row, name, initials, headshot, line, recent_values)
        + "</div>",
        unsafe_allow_html=True,
    )

    card_key = (
        f"{safe_str(row.get('game_id')) or 'g'}_"
        f"{safe_str(row.get('player_id')) or 'p'}_"
        f"{safe_str(row.get('market')) or 'm'}"
    )
    if st.button(
        "Open full player card",
        key=f"open_full_{card_key}",
        use_container_width=True,
    ):
        request_player_card(
            safe_str(row.get("sport")) or "NBA",
            row.get("player_id"),
            row.get("game_id"),
            row.get("market"),
        )
