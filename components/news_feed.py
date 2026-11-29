"""Inline Telegram news feed for a sport page.

Reads today's parsed news (ET) and renders it as a card feed. Rendered inside
the sport's main page tabs, not as a standalone page.
"""

import ast
import base64
import html
import io
import math
import re
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path
from zoneinfo import ZoneInfo

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

from config import LLM_NEWS_SPORTS, NEWS_SPORT_CHANNELS
from data.loaders import load_llm_news_today, load_news_today
from utils.errors import log_exception
from utils.formatting import safe_str

_ASSETS_DIR = Path(__file__).resolve().parents[1] / "assets"

NEWS_TZ = ZoneInfo("America/New_York")

_EMOJI_RE = re.compile(
    "[\U0001F000-\U0001FAFF\U00002600-\U000027BF\U0001F1E6-\U0001F1FF"
    "\U00002B00-\U00002BFF\U0000FE00-\U0000FE0F\U0000200D\U000020E3]+"
)

COLORS = {
    "injury": "#ef4444",
    "lineup": "#3b82f6",
    "transaction": "#22c55e",
    "ai": "#ff9000",
    "news": "#9090a8",
}


@lru_cache(maxsize=1)
def _ai_icon_uri() -> str:
    """Return the ph icon as a centered, square data URI.

    The source PNG has asymmetric transparent padding (content sits left of
    center), which makes ``background-size: cover`` look off-center. Crop to
    the visible pixels, then re-center on a square canvas with a small margin.
    """
    try:
        raw = (_ASSETS_DIR / "phicon.png").read_bytes()
    except OSError:
        return ""

    try:
        from PIL import Image

        image = Image.open(io.BytesIO(raw)).convert("RGBA")
        # Threshold alpha first: getbbox() otherwise picks up near-transparent
        # edge pixels and keeps the original off-center framing.
        alpha = image.getchannel("A").point(lambda value: 255 if value > 24 else 0)
        bbox = alpha.getbbox()
        if bbox:
            image = image.crop(bbox)
            side = max(image.size)
            pad = max(1, round(side * 0.04))
            canvas = Image.new("RGBA", (side + 2 * pad, side + 2 * pad), (0, 0, 0, 0))
            offset = (
                (canvas.width - image.width) // 2,
                (canvas.height - image.height) // 2,
            )
            canvas.paste(image, offset, image)
            buffer = io.BytesIO()
            canvas.save(buffer, format="PNG")
            raw = buffer.getvalue()
    except Exception:
        pass

    return "data:image/png;base64," + base64.b64encode(raw).decode("ascii")


def _strip_emoji(text: str) -> str:
    return re.sub(r"\s{2,}", " ", _EMOJI_RE.sub("", text)).strip()


def relative_time(ts_val) -> str:
    if ts_val is None:
        return ""
    try:
        if isinstance(ts_val, str):
            ts = datetime.fromisoformat(ts_val.replace(" ", "T").replace("Z", "+00:00"))
        else:
            ts = pd.Timestamp(ts_val).to_pydatetime()
        if ts.tzinfo is None:
            ts = ts.replace(tzinfo=timezone.utc)
        diff = int((datetime.now(timezone.utc) - ts).total_seconds())
        if diff < 60:
            return f"{diff}s ago"
        if diff < 3600:
            return f"{diff // 60}m ago"
        if diff < 86400:
            return f"{diff // 3600}h ago"
        return f"{diff // 86400}d ago"
    except Exception:
        return ""


def _body_parts(row) -> list[str]:
    parts = row.get("body_parts")
    if isinstance(parts, str):
        try:
            parts = ast.literal_eval(parts)
        except (ValueError, SyntaxError):
            parts = []
    if not isinstance(parts, (list, tuple)):
        return []
    return [str(p).title() for p in parts if p]


def _int_or_none(value):
    try:
        if value is None:
            return None
        if isinstance(value, float) and math.isnan(value):
            return None
        return int(value)
    except (TypeError, ValueError):
        return None


_FEED_CSS = """
body { margin: 0; background: transparent; }
.ph-news-feed { display: flex; flex-direction: column; font-family: 'Segoe UI', system-ui, sans-serif; }
.ph-news-card {
    position: relative;
    overflow: hidden;
    margin-bottom: 10px;
    padding: 13px 16px 12px 17px;
    border-radius: 12px;
    border: 1px solid #ffffff12;
    background:
        radial-gradient(170px 110px at -4% 18%, var(--ph-news-soft), transparent 72%),
        radial-gradient(240px 180px at 100% 0%, #ff900014, transparent 74%),
        linear-gradient(145deg, #1b1b26 0%, #111119 55%, #0c0c12 100%);
    box-shadow: 0 8px 22px #0000004d, inset 0 1px 0 #ffffff12;
    transition: border-color 0.18s ease, box-shadow 0.18s ease, transform 0.18s ease;
}
.ph-news-card:hover {
    border-color: var(--ph-news);
    box-shadow: 0 12px 28px #00000066, 0 0 0 1px var(--ph-news-soft), inset 0 1px 0 #ffffff18;
    transform: translateY(-1px);
}
.ph-news-card::before {
    content: "";
    position: absolute;
    left: 0; top: 0; bottom: 0;
    width: 3px;
    background: linear-gradient(180deg, var(--ph-news) 0%, var(--ph-news-soft) 60%, transparent 100%);
}
.ph-news-card::after {
    content: "";
    position: absolute;
    inset: 0;
    border-radius: 12px;
    padding: 1px;
    background: linear-gradient(135deg, var(--ph-news-soft) 0%, transparent 24%, #ffffff10 56%, #ff90001f 100%);
    -webkit-mask: linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0);
    -webkit-mask-composite: xor;
    mask: linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0);
    mask-composite: exclude;
    pointer-events: none;
    z-index: 2;
}
.ph-news-top {
    position: relative;
    z-index: 1;
    display: flex;
    align-items: center;
    gap: 11px;
    margin-bottom: 7px;
}
.ph-news-ident { flex: 1; min-width: 0; }
.ph-news-channel {
    display: block;
    font-size: 11px;
    font-weight: 600;
    color: #d8d8e4;
    line-height: 1.3;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}
.ph-news-badges { display: flex; align-items: center; gap: 6px; flex-shrink: 0; }
.ph-news-time {
    font-size: 10px;
    color: #56566a;
    font-family: 'DM Mono', monospace;
    letter-spacing: 0.03em;
    margin-left: 2px;
    white-space: nowrap;
}
.ph-news-avatar {
    width: 42px; height: 42px;
    flex: 0 0 42px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 13px;
    font-weight: 700;
    letter-spacing: 0.02em;
    border: 1px solid #ffffff1f;
    box-shadow: 0 6px 16px #00000066, inset 0 1px 0 #ffffff33;
}
.ph-news-avatar-tg {
    background: radial-gradient(circle at 35% 25%, #3fb0ec 0%, #0b5f96 72%);
    color: #eaf7ff;
    border-color: #5fc2ff55;
    box-shadow: 0 6px 16px #1f8fd155, inset 0 1px 0 #ffffff55;
}
.ph-news-avatar-ai {
    background-size: cover;
    background-position: center;
    border-color: #ff900044;
    box-shadow: 0 6px 16px #ff900033, inset 0 1px 0 #ffffff33;
}
.ph-news-text {
    position: relative;
    z-index: 1;
    font-size: 13px;
    font-weight: 600;
    color: #e8e8f0;
    line-height: 1.55;
    letter-spacing: 0.005em;
    white-space: pre-wrap;
}
.ph-news-tags { position: relative; z-index: 1; display: flex; flex-wrap: wrap; gap: 5px; margin-top: 7px; }
.ph-news-tag {
    font-size: 9px;
    font-weight: 500;
    color: #9090a8;
    background: #ffffff0a;
    border: 1px solid #ffffff14;
    border-radius: 999px;
    padding: 2px 8px;
    letter-spacing: 0.02em;
}
.ph-news-footer { position: relative; z-index: 1; display: flex; align-items: center; gap: 12px; margin-top: 9px; }
.ph-news-engagement { display: flex; align-items: center; gap: 14px; }
.ph-news-engagement span {
    display: inline-flex;
    align-items: center;
    font-size: 9px;
    color: #56566a;
    font-family: 'DM Mono', monospace;
    letter-spacing: 0.05em;
}
.ph-news-edited {
    font-size: 9px;
    color: #56566a;
    font-family: 'DM Mono', monospace;
    letter-spacing: 0.06em;
    margin-left: auto;
}
.ph-news-badge {
    font-size: 9px;
    font-weight: 600;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    padding: 2px 8px;
    border-radius: 999px;
    border: 1px solid;
    white-space: nowrap;
}
"""

_WARN_ICON = (
    '<svg width="11" height="11" viewBox="0 0 24 24" fill="none" '
    'stroke="currentColor" stroke-width="2" stroke-linecap="round" '
    'stroke-linejoin="round" style="vertical-align:-1px;margin-right:6px;">'
    '<path d="M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/>'
    '<path d="M12 9v4M12 17h.01"/></svg>'
)


def _badge(label: str, color: str) -> str:
    return (
        '<span class="ph-news-badge" '
        f'style="color:{color};background:{color}1f;border-color:{color}55;">'
        f"{html.escape(label)}</span>"
    )


def render_card(row) -> str:
    channel = (
        safe_str(row.get("channel_name"))
        or safe_str(row.get("channel"))
        or "Telegram"
    )
    channel_label = channel.replace("_", " ").title()
    text = html.escape(_strip_emoji(safe_str(row.get("text"))))
    event = safe_str(row.get("event_type"), "news").lower()
    status = safe_str(row.get("injury_status"))
    parts = _body_parts(row)

    message_ts = row.get("message_ts")
    edit_ts = row.get("edit_ts")
    edited = (
        not pd.isna(edit_ts)
        and safe_str(edit_ts) != ""
        and safe_str(edit_ts) != safe_str(message_ts)
    )
    ts_str = relative_time(message_ts)

    is_ai = event == "ai"
    event_label = "AI" if is_ai else event
    if is_ai:
        channel_label = "PropHub AI"
    color = COLORS.get(event, COLORS["news"])

    icon_uri = _ai_icon_uri() if is_ai else ""
    if icon_uri:
        avatar_html = (
            '<div class="ph-news-avatar ph-news-avatar-ai" '
            'aria-label="AI"></div>'
        )
    elif is_ai:
        avatar_html = (
            '<div class="ph-news-avatar ph-news-avatar-ai">AI</div>'
        )
    else:
        avatar_html = '<div class="ph-news-avatar ph-news-avatar-tg">TG</div>'

    status_badge = _badge(status, "#f59e0b") if status else ""
    parts_html = ""
    if parts:
        tags = "".join(
            f'<span class="ph-news-tag">{html.escape(p)}</span>' for p in parts
        )
        parts_html = f'<div class="ph-news-tags">{tags}</div>'

    edited_badge = (
        '<span class="ph-news-edited">edited</span>' if edited else ""
    )

    views = _int_or_none(row.get("views"))
    forwards = _int_or_none(row.get("forwards"))
    eye_icon = (
        '<svg width="10" height="10" viewBox="0 0 24 24" fill="none" '
        'stroke="#56566a" stroke-width="2" style="vertical-align:-1px;'
        'margin-right:4px;"><path d="M1 12s4-7 11-7 11 7 11 7-4 7-11 7S1 12 1 12z"/>'
        '<circle cx="12" cy="12" r="3"/></svg>'
    )
    share_icon = (
        '<svg width="10" height="10" viewBox="0 0 24 24" fill="none" '
        'stroke="#56566a" stroke-width="2" style="vertical-align:-1px;'
        'margin-right:4px;"><path d="M7 17 17 7M9 7h8v8"/></svg>'
    )
    engagement = []
    if views is not None:
        engagement.append(f"{eye_icon}{views}")
    if forwards is not None:
        engagement.append(f"{share_icon}{forwards}")

    engagement_html = ""
    if engagement:
        engagement_html = (
            '<div class="ph-news-engagement">'
            + "".join(f"<span>{item}</span>" for item in engagement)
            + "</div>"
        )

    footer_html = ""
    if engagement_html or edited_badge:
        footer_html = (
            '<div class="ph-news-footer">'
            + engagement_html
            + edited_badge
            + "</div>"
        )

    return (
        f'<div class="ph-news-card" style="--ph-news:{color};'
        f'--ph-news-soft:{color}22;">'
        '<div class="ph-news-top">'
        + avatar_html
        + '<div class="ph-news-ident">'
        f'<span class="ph-news-channel">{html.escape(channel_label)}</span>'
        "</div>"
        '<div class="ph-news-badges">'
        + _badge(event_label, color)
        + status_badge
        + f'<span class="ph-news-time">{ts_str}</span>'
        "</div>"
        "</div>"
        f'<div class="ph-news-text">{text}</div>'
        + parts_html
        + footer_html
        + "</div>"
    )


def _filter_by_sport(df: pd.DataFrame, sport: str | None) -> pd.DataFrame:
    """Keep only items from the Telegram channels assigned to a sport."""
    if not sport:
        return df

    channels = {
        str(channel).lower()
        for channel in NEWS_SPORT_CHANNELS.get(sport.upper(), ())
    }
    if not channels:
        return df.iloc[0:0]

    if "channel" not in df.columns:
        return df.iloc[0:0]

    mask = df["channel"].apply(lambda value: safe_str(value).lower() in channels)
    return df[mask]


def render(sport: str | None = None) -> None:
    tg_error = None
    try:
        df = load_news_today()
        df = _filter_by_sport(df, sport)
    except Exception as exc:
        log_exception("Could not load today's Telegram news", exc)
        tg_error = exc
        df = pd.DataFrame()

    ai_error = None
    if sport and sport.upper() in LLM_NEWS_SPORTS:
        try:
            ai_df = load_llm_news_today(sport)
        except Exception as exc:
            log_exception(f"Could not load AI news for {sport}", exc)
            ai_error = exc
            ai_df = pd.DataFrame()
        if not ai_df.empty:
            df = pd.concat([df, ai_df], ignore_index=True) if not df.empty else ai_df

    if tg_error:
        st.error("Could not load today's Telegram news.")

    if ai_error:
        st.caption("AI feed unavailable right now.")

    if df.empty:
        if sport and not NEWS_SPORT_CHANNELS.get(sport.upper()):
            st.info(f"No {sport} news yet for today.")
        else:
            st.info(
                f"No parsed {sport} news yet for today."
                if sport
                else "No parsed news yet for today."
            )
        return

    if "sort_ts" in df.columns:
        df = df.sort_values("sort_ts", ascending=False, na_position="last").reset_index(
            drop=True
        )

    types = sorted({safe_str(t, "news") for t in df["event_type"].dropna().tolist()})
    if sport and sport.upper() in LLM_NEWS_SPORTS and "AI" not in types:
        types = ["AI"] + types

    col_type, col_note = st.columns([1, 3])
    with col_type:
        type_filter = st.selectbox("Type", ["All"] + types, key="news_type_filter")
    with col_note:
        st.markdown(
            '<div style="font-family:\'DM Mono\',monospace;font-size:9px;color:#f59e0b;'
            'letter-spacing:0.06em;text-transform:uppercase;text-align:right;'
            'padding-top:28px;">'
            + _WARN_ICON
            + "Feed resets at midnight ET</div>",
            unsafe_allow_html=True,
        )

    filtered = df.copy()
    if type_filter != "All":
        filtered = filtered[filtered["event_type"] == type_filter]

    if filtered.empty:
        st.info("No items match the current filters.")
        return

    counts = filtered["event_type"].value_counts().to_dict()
    summary_parts = [f'<span style="color:#9090a8;">{len(filtered)} items</span>']
    for key, label in (
        ("injury", "injury"),
        ("lineup", "lineup"),
        ("transaction", "transaction"),
        ("AI", "AI"),
    ):
        count = counts.get(key, 0)
        if count:
            summary_parts.append(
                f'<span style="color:{COLORS[key.lower()]};">{count} {label}</span>'
            )

    st.markdown(
        '<div style="font-family:\'DM Mono\',monospace;font-size:10px;'
        'letter-spacing:0.07em;padding:6px 0 10px;border-bottom:1px solid #ffffff06;'
        'margin-bottom:8px;display:flex;gap:14px;">'
        + " · ".join(summary_parts)
        + "</div>",
        unsafe_allow_html=True,
    )

    cards = "".join(render_card(row) for _, row in filtered.iterrows())
    icon_uri = _ai_icon_uri()
    avatar_css = (
        ".ph-news-avatar-ai{"
        f"background-image:url({icon_uri});"
        "}"
        if icon_uri
        else ""
    )
    feed_html = (
        "<style>"
        + _FEED_CSS
        + avatar_css
        + "</style>"
        + '<div class="ph-news-feed">'
        + cards
        + "</div>"
    )

    height = min(1350, 80 + len(filtered) * 160)
    components.html(feed_html, height=height, scrolling=True)
