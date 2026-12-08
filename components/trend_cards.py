import html

import streamlit as st

from components.prop_card import _metric as _prop_metric, _recent_chart_l5
from utils.formatting import as_list, coerce_float, fmt, safe_str, signed
from utils.player_card import request_player_card
from utils.theme import ACCENT, DANGER, MUTED, icon_markdown


CATEGORY_LABELS = {
    "over_performer": "Over Performer",
    "under_performer": "Under Performer",
    "consistent_over": "Consistent Over",
    "consistent_under": "Consistent Under",
    "watch": "Watchlist",
}

# Compact pill label + tone class. Tones match the neon badge palette in theme.py.
SIGNAL_META = {
    "over_performer": ("is-over", "Over"),
    "under_performer": ("is-under", "Under"),
    "watch": ("is-watch", "Watch"),
    "consistent_over": ("is-streak-over", "Consistent Over"),
    "consistent_under": ("is-streak-under", "Consistent Under"),
}

_STREAK_ICONS = {
    # The badge art ships one shared "consistent over/under" crosshair, so the
    # streak arrows are drawn in CSS/SVG to keep the two directions distinct.
    "is-streak-over": "M6 18 L18 6 M9 6 H18 V15",
    "is-streak-under": "M6 6 L18 18 M9 18 H18 V9",
}

_STATUS_COLORS = {
    "building": "#56566a",
    "ok": "#22c55e",
    "form": "#9090a8",
}


def _pct(value, digits: int = 1) -> str:
    number = coerce_float(value)
    return "—" if number is None else f"{number:.{digits}f}%"


def _initials(name: str) -> str:
    suffixes = {"jr", "sr", "ii", "iii", "iv", "v"}
    parts = [
        part.strip(".")
        for part in name.split()
        if part.strip(".") and part.strip(".").lower() not in suffixes
    ]
    if not parts:
        return "?"
    if len(parts) == 1:
        return parts[0][:2].upper()
    return (parts[0][0] + parts[-1][0]).upper()


def _headshot(row) -> str:
    name = safe_str(row.get("player_name"), "Player")
    url = safe_str(row.get("headshot_url"))
    initials = html.escape(_initials(name))
    fallback = f'<span class="ph-trend-initials">{initials}</span>'

    if not url:
        return f'<div class="ph-trend-avatar">{fallback}</div>'

    url = html.escape(url, quote=True)
    return (
        '<div class="ph-trend-avatar">'
        f"{fallback}"
        f'<img src="{url}" alt="" loading="lazy" '
        f"onerror=\"this.style.display='none'\" />"
        "</div>"
    )


def _badge(label: str, color: str) -> str:
    return (
        f'<span class="ph-trend-status" style="color:{color};'
        f'border-color:{color}40;background:{color}14;">'
        f"{html.escape(label)}</span>"
    )


def _signal_pill(category: str) -> str:
    tone, label = SIGNAL_META.get(category, ("", CATEGORY_LABELS.get(category, category)))
    path = _STREAK_ICONS.get(tone)
    if path:
        icon = (
            f'<span class="ph-signal-ic is-drawn {tone}" aria-hidden="true">'
            '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            'stroke-width="3" stroke-linecap="round" stroke-linejoin="round">'
            f'<path d="{path}" /></svg></span>'
        )
    else:
        icon = f'<span class="ph-signal-ic {tone}" aria-hidden="true"></span>'
    tone_class = f" {tone}" if tone else ""
    return (
        f'<span class="ph-trend-signal{tone_class}">'
        f"{icon}"
        f'<span class="ph-trend-signal-text">{html.escape(label)}</span>'
        "</span>"
    )


def _metric(label: str, value: str, tone: str | None = None) -> str:
    value_class = "ph-trend-metric-value"
    if tone:
        value_class += f" is-{tone}"
    return (
        '<div class="ph-trend-metric">'
        f'<span class="ph-trend-metric-label">{html.escape(label)}</span>'
        f'<span class="{value_class}">{html.escape(value)}</span>'
        "</div>"
    )


def _form_tone(row) -> str | None:
    form = coerce_float(row.get("form_z"))
    if form is None:
        return None
    if form >= 0.5:
        return "good"
    if form <= -0.5:
        return "bad"
    return None


def _form_segments(row) -> list[tuple[str, str, str | None]]:
    segments = [
        ("L5", fmt(row.get("l5_avg")), None),
        ("L10", fmt(row.get("l10_avg")), None),
        ("Season", fmt(row.get("season_avg")), None),
        ("Form", signed(row.get("form_z"), 2, "σ"), _form_tone(row)),
    ]
    line = coerce_float(row.get("line"))
    if line is not None:
        segments.append(("Line", fmt(line), "accent"))
    return segments


def _market_segments(row, category: str) -> list[tuple[str, str, str | None]]:
    over_hits = coerce_float(row.get("over_hits"), 0) or 0
    under_hits = coerce_float(row.get("under_hits"), 0) or 0

    market_over = coerce_float(row.get("market_over_prob"))
    if category == "consistent_under":
        hit_rate = row.get("under_rate")
        market_rate = 100 - market_over if market_over is not None else None
    else:
        hit_rate = row.get("over_rate")
        market_rate = market_over

    return [
        ("O/U", f"{int(over_hits)}-{int(under_hits)}", None),
        ("Hit", _pct(hit_rate), None),
        ("Mkt", _pct(market_rate), None),
        ("Edge", signed(row.get("shrunk_edge_pp"), 1, "pp"), "accent"),
        ("ROI", signed(row.get("roi"), 1, "%"), None),
    ]


def _watch_segments(row) -> list[tuple[str, str, str | None]]:
    segments: list[tuple[str, str, str | None]] = [
        ("Line", fmt(row.get("line")), "accent"),
        ("L5", fmt(row.get("l5_avg")), None),
        ("Form", signed(row.get("form_z"), 1, "σ"), _form_tone(row)),
    ]
    if coerce_float(row.get("line_move")) is not None:
        segments.append(("Move", signed(row.get("line_move"), 1), None))
    if coerce_float(row.get("shrunk_edge_pp")) is not None:
        segments.append(("Edge", signed(row.get("shrunk_edge_pp"), 1, "pp"), None))
    return segments


def _trend_detail(row, category: str) -> str:
    market_label = safe_str(row.get("market_label"), safe_str(row.get("market"), "Stat"))
    line = coerce_float(row.get("line"))
    values = as_list(row.get("recent_values"))
    labels = as_list(row.get("recent_labels"))
    trend = coerce_float(row.get("trend"), 0) or 0
    trend_color = ACCENT if trend > 0 else DANGER if trend < 0 else MUTED

    over_hits = int(coerce_float(row.get("over_hits"), 0) or 0)
    under_hits = int(coerce_float(row.get("under_hits"), 0) or 0)
    n_graded = int(coerce_float(row.get("n_graded"), 0) or 0)
    market_over = coerce_float(row.get("market_over_prob"))

    if category in ("under_performer", "consistent_under"):
        hit_label = "Under"
        hits = under_hits
        hit_rate = coerce_float(row.get("under_rate"))
        market_rate = 100 - market_over if market_over is not None else None
    else:
        hit_label = "Over"
        hits = over_hits
        hit_rate = coerce_float(row.get("over_rate"))
        market_rate = market_over

    form_z = coerce_float(row.get("form_z"))
    has_sample = n_graded > 0
    form_color = (
        ACCENT
        if (form_z or 0) > 0
        else DANGER
        if (form_z or 0) < 0
        else MUTED
    )

    metric_parts = [
        _prop_metric("Season", fmt(row.get("season_avg"), default="—")),
        _prop_metric("L5", fmt(row.get("l5_avg"), default="0.0")),
        _prop_metric("L10", fmt(row.get("l10_avg"), default="0.0")),
        _prop_metric(
            "Trend",
            signed(trend, 2, default="0.00"),
            trend_color,
            "L5 − L10",
        ),
    ]
    if has_sample:
        metric_parts.append(
            _prop_metric(hit_label, f"{hits}/{n_graded}", sub=f"{n_graded} graded")
        )
    else:
        metric_parts.append(
            _prop_metric("Form", signed(form_z, 2, "σ"), form_color, "L5 vs season")
        )
    metrics = "".join(metric_parts)

    rate = max(0, min(100, hit_rate if hit_rate is not None else 0))
    meter = (
        '<div class="ph-prop-meter">'
        f'<div class="ph-prop-meter-fill" style="width:{rate:.1f}%;'
        f'background:linear-gradient(90deg,{ACCENT}88,{ACCENT});'
        f'box-shadow:0 0 8px {ACCENT}66;"></div>'
        "</div>"
    )
    hit_panel = (
        '<div class="ph-prop-market">'
        '<div class="ph-prop-market-head">'
        '<span class="ph-prop-market-name">Hit rate vs market</span>'
        "</div>"
        '<div class="ph-prop-prob">'
        f"<span>Model {_pct(hit_rate)}</span><span>Market {_pct(market_rate)}</span>"
        "</div>"
        + meter
        + "</div>"
    )
    track_panel = (
        '<div class="ph-prop-market">'
        '<div class="ph-prop-market-head">'
        '<span class="ph-prop-market-name">Track record</span>'
        "</div>"
        '<div class="ph-prop-prob">'
        f"<span>O/U {over_hits}-{under_hits}</span><span>{n_graded} graded</span>"
        "</div>"
        '<div class="ph-prop-market-edge">'
        f"Edge {signed(row.get('shrunk_edge_pp'), 1, 'pp')} · "
        f"ROI {signed(row.get('roi'), 1, '%')}"
        "</div>"
        "</div>"
    )
    markets_html = (
        '<div class="ph-prop-markets">' + hit_panel + track_panel + "</div>"
        if has_sample
        else ""
    )

    line_pill = f"Line {fmt(line)}" if line is not None else "No line"
    return (
        '<div class="ph-prop-chart-panel">'
        '<div class="ph-prop-detail-head">'
        f'<span class="ph-prop-detail-title">{html.escape(market_label)} · L5</span>'
        f'<span class="ph-prop-avg-pill">{html.escape(line_pill)}</span>'
        "</div>"
        + _recent_chart_l5(values, labels, line, line_label="line")
        + "</div>"
        '<div class="ph-prop-metrics">' + metrics + "</div>"
        + markets_html
    )


def render_trend_card(row, category: str) -> None:
    name = html.escape(safe_str(row.get("player_name"), "Unknown"))
    team = safe_str(row.get("team_abbr"))
    opponent = safe_str(row.get("opponent_abbr"))
    market = html.escape(safe_str(row.get("market_label"), safe_str(row.get("market"), "")))
    sample = safe_str(row.get("sample_status"))
    reason = html.escape(safe_str(row.get("reason")))

    meta_bits = [part for part in (team, f"vs {opponent}" if opponent else "") if part]
    meta = html.escape(" ".join(meta_bits))

    if category in ("over_performer", "under_performer"):
        segments = _form_segments(row)
    elif category in ("consistent_over", "consistent_under"):
        segments = _market_segments(row, category)
    else:
        segments = _watch_segments(row)

    status_badge = ""
    if sample == "building":
        n = int(coerce_float(row.get("n_graded"), 0) or 0)
        status_badge = _badge(f"Building {n}/8", _STATUS_COLORS["building"])
    elif sample == "ok":
        status_badge = _badge("Sample ok", _STATUS_COLORS["ok"])
    elif sample == "form":
        status_badge = _badge("Form", _STATUS_COLORS["form"])

    reason_html = (
        f'<div class="ph-trend-reason">{reason}</div>' if reason else ""
    )
    metrics_html = "".join(_metric(label, value, tone) for label, value, tone in segments)

    html_block = (
        '<div class="ph-trend-card">'
        '<div class="ph-trend-aura"></div>'
        + _headshot(row)
        + '<div class="ph-trend-body">'
        '<div class="ph-trend-head">'
        '<div class="ph-trend-id">'
        f'<span class="ph-trend-name">{name}</span>'
        f'<span class="ph-trend-meta">{meta}</span>'
        "</div>"
        f"{status_badge}"
        "</div>"
        '<div class="ph-trend-sub">'
        f'<span class="ph-trend-market">{market}</span>'
        f"{_signal_pill(category)}"
        "</div>"
        f'<div class="ph-trend-metrics">{metrics_html}</div>'
        f"{reason_html}"
        "</div>"
        "</div>"
    )

    st.markdown(html_block, unsafe_allow_html=True)

    expander_key = (
        f"prop_exp_trend_{safe_str(row.get('sport')) or 's'}_"
        f"{category}_{safe_str(row.get('player_id')) or 'p'}_"
        f"{safe_str(row.get('market')) or 'm'}_"
        f"{int(coerce_float(row.get('rank'), 0) or 0)}"
    )
    with st.container(key=expander_key, gap=None):
        with st.expander(f"{icon_markdown('chart-simple.svg')} Expand"):
            st.markdown(_trend_detail(row, category), unsafe_allow_html=True)
            on_slate = str(row.get("is_on_slate")).lower() in ("true", "1", "yes")
            if on_slate and st.button(
                "Open full player card",
                key=f"trend_full_{expander_key}",
                use_container_width=True,
            ):
                request_player_card(
                    safe_str(row.get("sport")) or "NBA",
                    row.get("player_id"),
                    row.get("game_id"),
                    row.get("market"),
                )
