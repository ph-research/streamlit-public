"""Two-tier prop card.

Summary row (always visible): player identity, a compact recent-form graph, the
line with best books, and the most pronounced prediction-market lean.
The L5 stat chart, metrics, prediction-market panels and per-book grid live
behind a detail expander.

Styling comes from the shared classes in utils/theme.py. Colors that vary with
the data (trend, take) are the only inline values and use theme tokens.
"""

import html

import streamlit as st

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
from utils.theme import ACCENT, DANGER, DIM, INFO, MUTED, TEXT, icon_markdown

_LEAN_LABELS = {"TAKE OVER": "Over lean", "TAKE UNDER": "Under lean", "PASS": "Even"}
_LEAN_COLORS = {"TAKE OVER": ACCENT, "TAKE UNDER": INFO, "PASS": MUTED}

_KALSHI_ICON = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
    'stroke-linecap="round" stroke-linejoin="round"><path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/></svg>'
)

_POLY_ICON = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
    'stroke-linecap="round" stroke-linejoin="round"><path d="m12 3 9 5-9 5-9-5 9-5z"/>'
    '<path d="m3 13 9 5 9-5M3 18l9 5 9-5"/></svg>'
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
            f'<div class="ph-prop-book-line"><span class="o">O</span>'
            f"{side_text(entry.get('over'))}</div>"
            f'<div class="ph-prop-book-line"><span class="u">U</span>'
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


def _recent_chart_l5(values, labels, line, line_label: str = "avg line") -> str:
    """L5 bar chart with the stat value on every bar plus the game/opponent below."""
    label_list = as_list(labels)
    pairs: list[tuple[float, str]] = []
    for index, value in enumerate(as_list(values)):
        number = coerce_float(value)
        if number is None:
            continue
        label = str(label_list[index]) if index < len(label_list) else ""
        pairs.append((number, label))

    pairs = pairs[:5]
    if not pairs:
        return '<div class="pe-line-note">No recent games logged yet.</div>'

    pairs.reverse()
    scale = max([value for value, _ in pairs] + ([line] if line is not None else [0]))
    scale = scale * 1.15 if scale > 0 else 1
    bar_max = 110

    columns = []
    for value, _ in pairs:
        height = max(6, min(bar_max, value / scale * bar_max))
        tone = "is-over" if line is None or value >= line else "is-under"
        columns.append(
            '<div class="ph-prop-col">'
            f'<span class="ph-prop-col-val">{value:.0f}</span>'
            f'<div class="ph-prop-col-bar {tone}" style="height:{height:.1f}px;"></div>'
            "</div>"
        )

    line_html = ""
    if line is not None and line > 0:
        offset = min(bar_max, line / scale * bar_max)
        line_html = (
            f'<div class="ph-prop-line" style="bottom:{offset:.1f}px;">'
            f"<span>{html.escape(line_label)} {fmt(line)}</span></div>"
        )

    x_labels = "".join(
        f'<div class="ph-prop-xlabel">{html.escape(label)}</div>' for _, label in pairs
    )

    return (
        '<div class="ph-prop-chart">'
        f'<div class="ph-prop-plot" style="height:{bar_max + 24}px;">'
        + line_html
        + "".join(columns)
        + "</div>"
        '<div class="ph-prop-xaxis">' + x_labels + "</div>"
        "</div>"
    )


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


def _detail(row, line, recent_values: list, recent_labels: list, trend_color: str, trend: float) -> str:
    n_recent = len(recent_values)
    n5, n10 = min(n_recent, 5), min(n_recent, 10)
    hits5 = int(coerce_float(row.get("over_hits_l5"), 0) or 0)
    hits10 = int(coerce_float(row.get("over_hits_l10"), 0) or 0)

    metrics = "".join(
        [
            _metric("Season", fmt(row.get("season_avg"), default="—")),
            _metric("L5", fmt(row.get("l5_avg"), default="0.0")),
            _metric("L10", fmt(row.get("l10_avg"), default="0.0")),
            _metric("Trend", signed(trend, 2, default="0.00"), trend_color, "L5 − L10"),
            _metric(
                "Over",
                f"{hits5}/{n5}",
                sub=f"{hits10}/{n10} L10",
            ),
        ]
    )

    return (
        '<div class="ph-prop-chart-panel">'
        '<div class="ph-prop-detail-head">'
        '<span class="ph-prop-detail-title">Recent form · L5</span>'
        f'<span class="ph-prop-avg-pill">Avg line {fmt(line)}</span>'
        "</div>"
        + _recent_chart_l5(recent_values, recent_labels, line)
        + "</div>"
        '<div class="ph-prop-metrics">'
        + metrics
        + "</div>"
        '<div class="ph-prop-markets">'
        + _market_block(row, "kalshi", "Kalshi")
        + _market_block(row, "polymarket", "Polymarket")
        + "</div>"
        + _render_books(row)
    )


def render_prop_card(row) -> None:
    name = html.escape(str(row.get("player_name") or "Unknown"))
    headshot = str(row.get("headshot_url") or "").strip()
    initials = "".join(part[0] for part in str(row.get("player_name") or "?").split()[:2]).upper()

    line = coerce_float(row.get("line"))
    recent_values = as_list(row.get("recent_values"))
    recent_labels = as_list(row.get("recent_labels"))
    trend = coerce_float(row.get("trend"), 0) or 0
    trend_color = ACCENT if trend > 0 else DANGER if trend < 0 else MUTED

    st.markdown(
        '<div class="ph-prop-card">'
        + _summary(row, name, initials, headshot, line, recent_values)
        + "</div>",
        unsafe_allow_html=True,
    )

    expander_key = (
        f"prop_exp_{safe_str(row.get('game_id')) or 'g'}_"
        f"{safe_str(row.get('player_id')) or 'p'}_"
        f"{safe_str(row.get('market')) or 'm'}"
    )
    with st.container(key=expander_key, gap=None):
        with st.expander(f"{icon_markdown('chart-simple.svg')} Expand"):
            st.markdown(
                _detail(row, line, recent_values, recent_labels, trend_color, trend),
                unsafe_allow_html=True,
            )
