"""Game odds summary and per-book table for the matchup page."""

import html

import streamlit as st

from utils.books import book_badge, book_label
from utils.formatting import as_list, coerce_float, fmt, odds, safe_str

_COINS_ICON = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
    'stroke-linecap="round" stroke-linejoin="round"><ellipse cx="9" cy="7" rx="6" ry="3"/>'
    '<path d="M3 7v5c0 1.7 2.7 3 6 3s6-1.3 6-3V7M3 12v5c0 1.7 2.7 3 6 3 1 0 2-.1 2.8-.3"/>'
    '<ellipse cx="16" cy="14" rx="5" ry="2.5"/><path d="M11 14v4c0 1.4 2.2 2.5 5 2.5s5-1.1 5-2.5v-4"/></svg>'
)

_TREND_ICON = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
    'stroke-linecap="round" stroke-linejoin="round"><path d="M3 17 9 11l4 4 8-8"/>'
    '<path d="M17 7h4v4"/></svg>'
)

_BALL_ICON = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
    'stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/>'
    '<path d="M3 12h18M12 3v18M5.6 5.6c3.5 3.5 3.5 9.3 0 12.8M18.4 5.6c-3.5 3.5-3.5 9.3 0 12.8"/></svg>'
)

_LAYERS_ICON = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
    'stroke-linecap="round" stroke-linejoin="round"><path d="m12 3 9 5-9 5-9-5 9-5z"/>'
    '<path d="m3 13 9 5 9-5M3 18l9 5 9-5"/></svg>'
)

_BOOK_ICON = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
    'stroke-linecap="round" stroke-linejoin="round"><path d="M4 4h9a3 3 0 0 1 3 3v13'
    'a2 2 0 0 0-2-2H4V4z"/><path d="M20 4h-2a2 2 0 0 0-2 2v14a2 2 0 0 1 2-2h2V4z"/></svg>'
)

_TARGET_ICON = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
    'stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="8"/>'
    '<circle cx="12" cy="12" r="3"/></svg>'
)

_SWAP_ICON = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
    'stroke-linecap="round" stroke-linejoin="round"><path d="M4 8h14l-3-3M20 16H6l3 3"/></svg>'
)


def _book_rows(game_lines: list[dict]) -> dict[str, dict]:
    books: dict[str, dict] = {}
    for line in game_lines:
        if not isinstance(line, dict):
            continue
        book = safe_str(line.get("book"))
        market = safe_str(line.get("market"))
        side = safe_str(line.get("side")).lower()
        if not book or not market or not side:
            continue
        entry = books.setdefault(book, {"name": book, "markets": {}})
        entry["markets"].setdefault(market, {})[side] = line
    return books


def _value(row: dict | None, key: str = "line"):
    if not row:
        return None
    return coerce_float(row.get(key))


def _price(line, price) -> tuple[str, str]:
    if coerce_float(line) is None:
        return "—", "is-neutral"
    text = fmt(line)
    if coerce_float(price) is not None:
        text += f" ({odds(price)})"
    return text, "is-blue"


def _panel(title: str, icon: str, lines: str, extra_class: str = "") -> str:
    return (
        f'<div class="ph-odds-panel {extra_class}">'
        f'<div class="ph-odds-head">{icon}<span>{html.escape(title)}</span></div>'
        f"{lines}"
        "</div>"
    )


def _odds_line(label: str, value: str, tone: str) -> str:
    return (
        '<div class="ph-odds-line">'
        f'<span class="ph-odds-label">{html.escape(label)}</span>'
        f'<span class="ph-odds-pill {tone}">{html.escape(value)}</span>'
        "</div>"
    )


def _ml_value(value) -> tuple[str, str]:
    number = coerce_float(value)
    if number is None:
        return "—", "is-neutral"
    return odds(number), "is-green" if number > 0 else "is-red"


def _book_pair(left: str, right: str, sign: bool = False) -> str:
    def cell(value: str) -> str:
        if value == "—":
            return '<span class="ph-book-dash">—</span>'
        cls = ""
        if sign:
            number = coerce_float(value)
            if number is not None:
                cls = "pos" if number > 0 else "neg"
        return (
            f'<span class="{cls}">{html.escape(value)}</span>'
            if cls
            else f"<span>{html.escape(value)}</span>"
        )

    return (
        '<span class="ph-book-pair">'
        + cell(left)
        + "<i>/</i>"
        + cell(right)
        + "</span>"
    )


def _book_table(books: dict[str, dict]) -> str:
    if not books:
        return '<div class="ph-book-empty">No per-book detail available.</div>'

    header = (
        '<div class="ph-book-head">'
        f'<span class="ph-book-head-cell">{_BOOK_ICON}Book</span>'
        f'<span class="ph-book-head-cell">{_TARGET_ICON}ML A/H</span>'
        f'<span class="ph-book-head-cell">{_SWAP_ICON}Spread A/H</span>'
        f'<span class="ph-book-head-cell">{_LAYERS_ICON}Total O/U</span>'
        "</div>"
    )

    rows = []
    for book in sorted(books.values(), key=lambda value: value["name"].casefold()):
        label = book_label(book["name"])
        monogram, color = book_badge(label)
        markets = book["markets"]
        ml = markets.get("moneyline", {})
        spread = markets.get("spread", {})
        total = markets.get("game_total", {})

        away_ml = _value(ml.get("away"), "odds")
        home_ml = _value(ml.get("home"), "odds")
        ml_html = _book_pair(
            odds(away_ml) if away_ml is not None else "—",
            odds(home_ml) if home_ml is not None else "—",
            sign=True,
        )

        away_spread = _value(spread.get("away"))
        home_spread = _value(spread.get("home"))
        spread_html = _book_pair(fmt(away_spread), fmt(home_spread))

        total_line = _value(total.get("over"))
        total_html = (
            f'<span class="ph-book-pair"><span>{fmt(total_line)}</span></span>'
        )
        over_price = _value(total.get("over"), "odds")
        under_price = _value(total.get("under"), "odds")
        if total_line is not None and (over_price is not None or under_price is not None):
            total_html += (
                '<span class="ph-book-sub">('
                f"{odds(over_price)}/{odds(under_price)}"
                ")</span>"
            )
        if total_line is None:
            total_html = '<span class="ph-book-dash">—</span>'

        rows.append(
            '<div class="ph-book-row">'
            '<span class="ph-book-name">'
            f'<span class="ph-book-badge" style="color:{color};'
            f'border-color:{color}66;background:{color}14;">{html.escape(monogram)}</span>'
            f"<span>{html.escape(label)}</span></span>"
            f'<span class="ph-book-cell">{ml_html}</span>'
            f'<span class="ph-book-cell">{spread_html}</span>'
            f'<span class="ph-book-cell">{total_html}</span>'
            "</div>"
        )

    return header + '<div class="ph-book-list">' + "".join(rows) + "</div>"


def _market_summary(row) -> str:
    parts = []
    away_ml = coerce_float(row.get("away_moneyline"))
    home_ml = coerce_float(row.get("home_moneyline"))
    if away_ml is not None or home_ml is not None:
        parts.append(f"ML {odds(away_ml)} / {odds(home_ml)}")

    total = coerce_float(row.get("total_line"))
    if total is not None:
        parts.append(f"O/U {fmt(total)}")

    spread = coerce_float(row.get("home_spread"))
    if spread is not None:
        parts.append(f"Spread {fmt(spread)}")

    return " · ".join(parts)


def render_game_odds_card(row, game_lines, sport: str) -> None:
    lines = [line for line in as_list(game_lines) if isinstance(line, dict)]
    book_count = coerce_float(row.get("book_count"))
    summary = _market_summary(row)

    if not lines and not summary:
        st.info("No game odds published for this game yet.")
        return

    away_ml, away_ml_tone = _ml_value(row.get("away_moneyline"))
    home_ml, home_ml_tone = _ml_value(row.get("home_moneyline"))

    moneyline = _panel(
        "Moneyline",
        _COINS_ICON,
        _odds_line("Away", away_ml, away_ml_tone)
        + _odds_line("Home", home_ml, home_ml_tone),
    )

    away_line = row.get("away_spread")
    if coerce_float(away_line) is None and coerce_float(row.get("home_spread")) is not None:
        away_line = -coerce_float(row.get("home_spread"))
    away_spread_text, spread_tone = _price(
        away_line, row.get("away_spread_odds")
    )
    home_spread_text, _ = _price(
        row.get("home_spread"), row.get("home_spread_odds")
    )
    spread = _panel(
        "Spread",
        _TREND_ICON,
        _odds_line("Away", away_spread_text, spread_tone)
        + _odds_line("Home", home_spread_text, spread_tone),
        "is-spread",
    )

    total_line = coerce_float(row.get("total_line"))
    total_html = ""
    if total_line is not None:
        over_odds = odds(row.get("total_over_odds"))
        under_odds = odds(row.get("total_under_odds"))
        fair = fmt(row.get("fair_total"))
        total_html = (
            '<div class="ph-total-row">'
            f'<span class="ph-odds-pill is-green">O {fmt(total_line)}'
            f" ({html.escape(over_odds)})</span>"
            '<span class="ph-total-divider"></span>'
            f'<span class="ph-odds-pill is-red">U {fmt(total_line)}'
            f" ({html.escape(under_odds)})</span>"
            '<span class="ph-total-divider"></span>'
            '<span class="ph-total-fair"><span class="ph-total-fair-label">Fair</span>'
            f'<span class="ph-odds-pill is-neutral">{html.escape(fair)}</span></span>'
            "</div>"
        )
    else:
        total_html = '<div class="ph-total-row"><span class="ph-book-dash">—</span></div>'

    total = _panel("Total", _BALL_ICON, total_html, "is-total")

    books_html = (
        f'<div class="ph-odds-books">{_LAYERS_ICON}'
        f"<span>{int(book_count)} BOOKS</span></div>"
        if book_count
        else ""
    )

    html_card = (
        '<div class="ph-odds-card">'
        '<div class="ph-odds-header">'
        '<div class="ph-odds-title"><span class="ph-odds-bar"></span>Game Odds</div>'
        f"{books_html}"
        "</div>"
        '<div class="ph-odds-grid">'
        + moneyline
        + spread
        + "</div>"
        + total
        + '<div class="ph-odds-subhead">By book</div>'
        + _book_table(_book_rows(lines))
        + "</div>"
    )

    st.markdown(html_card, unsafe_allow_html=True)
