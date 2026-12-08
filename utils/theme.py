"""PropHub theme + injected CSS.

CSS selectors below target Streamlit's internal ``data-testid`` attributes for
the version pinned in ``requirements.txt``. They are not a public API. Before
changing the Streamlit pin, re-check every ``data-testid="st*"`` selector
against the new DOM.
"""

import base64
from functools import lru_cache
from pathlib import Path

import streamlit as st

PAGE_BG = "#0a0a10"
PANEL = "#0d0d14"
SURFACE = "#15151f"
ELEVATED = "#1e1e2a"
BORDER = "#ffffff0f"
BORDER_STRONG = "#ffffff1f"
TEXT = "#f0f0f5"
MUTED = "#9090a8"
DIM = "#56566a"
ACCENT = "#ff9000"
ACCENT_HOVER = "#ffa733"
ACCENT_DIM = "#ff900033"
DANGER = "#ef4444"
INFO = "#3b82f6"
SUCCESS = "#22c55e"
PURPLE = "#a855f7"

ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"
LOGO_PATH = ASSETS_DIR / "prophub.png"

BASE_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@700;800&family=DM+Mono:wght@400;500&display=swap');

:root {
    --ph-bg: #0a0a10;
    --ph-panel: #0d0d14;
    --ph-surface: #15151f;
    --ph-elevated: #1e1e2a;
    --ph-border: #ffffff0f;
    --ph-border-strong: #ffffff1f;
    --ph-text: #f0f0f5;
    --ph-muted: #9090a8;
    --ph-dim: #56566a;
    --ph-accent: #ff9000;
    --ph-accent-hover: #ffa733;
    --ph-accent-dim: #ff900033;
    --ph-danger: #ef4444;
    --ph-info: #3b82f6;
    --ph-purple: #a855f7;
    --ph-sans: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
}

html, body, .stApp, [data-testid="stAppViewContainer"] {
    background: #0a0a10 !important;
    color: #f0f0f5 !important;
}

header[data-testid="stHeader"],
#MainMenu,
footer,
[data-testid="stToolbar"],
[data-testid="stDecoration"],
section[data-testid="stSidebar"],
[data-testid="stSidebarCollapsedControl"],
[data-testid="stSidebarNav"] {
    display: none !important;
}

.block-container {
    padding-top: 1.25rem;
    padding-bottom: 2.5rem;
    max-width: 1180px;
}

section[data-testid="stSidebar"] {
    background: #0a0a10;
    border-right: 1px solid #ffffff0f;
}

::selection { background: #ff900055; color: #ffffff; }

::-webkit-scrollbar { width: 10px; height: 10px; }
::-webkit-scrollbar-track { background: #0a0a10; }
::-webkit-scrollbar-thumb { background: #2a2a38; border-radius: 5px; border: 2px solid #0a0a10; }
::-webkit-scrollbar-thumb:hover { background: #3a3a4a; }

/* Buttons */
div[data-testid="stButton"] > button,
div[data-testid="stDownloadButton"] > button {
    font-family: 'DM Mono', monospace !important;
    font-size: 10px !important;
    font-weight: 500 !important;
    letter-spacing: 0.12em !important;
    text-transform: uppercase !important;
    background: #15151f !important;
    border: 1px solid #ffffff14 !important;
    color: #c8c8d4 !important;
    border-radius: 5px !important;
    padding: 8px 14px !important;
    transition: background 0.15s ease, border-color 0.15s ease, color 0.15s ease !important;
}
div[data-testid="stButton"] > button:hover,
div[data-testid="stDownloadButton"] > button:hover {
    background: #ff9000 !important;
    border-color: #ff9000 !important;
    color: #0a0a10 !important;
}
div[data-testid="stButton"] > button:focus,
div[data-testid="stDownloadButton"] > button:focus {
    box-shadow: none !important;
}
div[data-testid="stButton"] > button[kind="primary"],
div[data-testid="stDownloadButton"] > button[kind="primary"] {
    background: #ff9000 !important;
    border-color: #ff9000 !important;
    color: #0a0a10 !important;
}
div[data-testid="stButton"] > button[kind="primary"]:hover {
    background: #ffa733 !important;
    border-color: #ffa733 !important;
}

/* Segmented control */
div[data-testid="stSegmentedControl"],
div[data-testid="stButtonGroup"] div[data-baseweb="button-group"] {
    background: #0d0d14 !important;
    border: 1px solid #ffffff0f !important;
    border-radius: 6px !important;
    padding: 3px !important;
    gap: 2px !important;
}
div[data-testid="stSegmentedControl"] label,
div[data-testid="stButtonGroup"] button[data-testid="stBaseButton-segmented_control"],
div[data-testid="stButtonGroup"] button[data-testid="stBaseButton-segmented_controlActive"] {
    font-family: 'DM Mono', monospace !important;
    font-size: 10px !important;
    font-weight: 500 !important;
    letter-spacing: 0.1em !important;
    text-transform: uppercase !important;
    color: #56566a !important;
    border-radius: 4px !important;
    border: none !important;
    box-shadow: none !important;
    background: transparent !important;
    padding: 7px 18px !important;
    transition: color 0.15s ease, background 0.15s ease !important;
}
div[data-testid="stSegmentedControl"] label[data-selected="true"],
div[data-testid="stButtonGroup"] button[data-testid="stBaseButton-segmented_controlActive"] {
    background: #ff9000 !important;
    color: #0a0a10 !important;
}
div[data-testid="stSegmentedControl"] label:hover,
div[data-testid="stButtonGroup"] button[data-testid="stBaseButton-segmented_control"]:hover {
    color: #f0f0f5 !important;
    background: #1e1e2a !important;
}
div[data-testid="stButtonGroup"] button[data-testid="stBaseButton-segmented_controlActive"]:hover {
    color: #0a0a10 !important;
    background: #ffa733 !important;
}

/* Inputs */
div[data-testid="stTextInput"] div[data-baseweb="input"],
div[data-testid="stNumberInput"] div[data-baseweb="input"],
div[data-testid="stDateInput"] div[data-baseweb="input"] {
    background: #0d0d14 !important;
    border: 1px solid #ffffff14 !important;
    border-radius: 6px !important;
    transition: border-color 0.15s ease, box-shadow 0.15s ease !important;
}
div[data-testid="stTextInput"] div[data-baseweb="input"]:focus-within,
div[data-testid="stNumberInput"] div[data-baseweb="input"]:focus-within {
    border-color: #ff9000 !important;
    box-shadow: 0 0 0 1px #ff900033 !important;
}
div[data-testid="stTextInput"] input,
div[data-testid="stNumberInput"] input {
    color: #f0f0f5 !important;
    font-family: 'DM Mono', monospace !important;
    font-size: 12px !important;
    caret-color: #ff9000 !important;
}
input::placeholder, textarea::placeholder { color: #56566a !important; }

div[data-testid="stSelectbox"] div[data-baseweb="select"] > div {
    background: #0d0d14 !important;
    border-color: #ffffff14 !important;
    border-radius: 6px !important;
    color: #f0f0f5 !important;
    font-family: 'DM Mono', monospace !important;
    font-size: 11px !important;
}
div[data-testid="stSelectbox"] div[data-baseweb="select"] > div:hover {
    border-color: #ffffff1f !important;
}
div[data-baseweb="popover"] ul {
    background: #15151f !important;
    border: 1px solid #ffffff14 !important;
}
div[data-baseweb="popover"] li {
    color: #c8c8d4 !important;
    font-family: 'DM Mono', monospace !important;
    font-size: 11px !important;
}
div[data-baseweb="popover"] li:hover { background: #ff900022 !important; color: #ff9000 !important; }

/* Tabs */
div[data-testid="stTabs"] div[data-baseweb="tab-list"] {
    gap: 22px !important;
    border-bottom: 1px solid #ffffff0f !important;
    background: transparent !important;
}
div[data-testid="stTabs"] button[data-baseweb="tab"] {
    background: transparent !important;
    border: none !important;
    border-radius: 0 !important;
    padding: 10px 0 !important;
    color: #56566a !important;
    font-family: 'DM Mono', monospace !important;
    font-size: 10px !important;
    font-weight: 500 !important;
    letter-spacing: 0.14em !important;
    text-transform: uppercase !important;
    transition: color 0.15s ease !important;
}
div[data-testid="stTabs"] button[data-baseweb="tab"]:hover { color: #c8c8d4 !important; }
div[data-testid="stTabs"] button[data-baseweb="tab"][aria-selected="true"] { color: #ff9000 !important; }
div[data-testid="stTabs"] div[data-baseweb="tab-highlight"] { background: #ff9000 !important; height: 2px !important; }
div[data-testid="stTabs"] div[data-baseweb="tab-border"] { background: #ffffff0f !important; }

/* Alerts, expanders, captions */
div[data-testid="stAlert"] {
    background: #0d0d14 !important;
    border: 1px solid #ffffff14 !important;
    border-radius: 6px !important;
    color: #c8c8d4 !important;
}
div[data-testid="stAlert"] p { color: #c8c8d4 !important; }
div[data-testid="stExpander"] {
    background: #0d0d14 !important;
    border: 1px solid #ffffff0f !important;
    border-radius: 6px !important;
}
div[data-testid="stExpander"] summary {
    color: #9090a8 !important;
    font-family: 'DM Mono', monospace !important;
    font-size: 10px !important;
    letter-spacing: 0.06em !important;
}
.stApp [class*="st-key-prop_exp_"] [data-testid="stExpander"] summary [data-testid="stMarkdownContainer"] {
    flex: 1 1 auto;
    text-align: center;
}
.stApp [class*="st-key-prop_exp_"] [data-testid="stExpander"] summary [data-testid="stMarkdownContainer"] p {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 6px;
}
div[data-testid="stCaptionContainer"], .stCaptionContainer {
    color: #56566a !important;
    font-family: 'DM Mono', monospace !important;
    font-size: 10px !important;
}
div[data-testid="stCode"] pre {
    background: #0d0d14 !important;
    border: 1px solid #ffffff14 !important;
    color: #ff9000 !important;
}

hr, div[data-testid="stDivider"] hr {
    border-color: #ffffff0f !important;
    margin: 14px 0 !important;
}

/* Brand */
.pe-header {
    display: flex;
    align-items: flex-end;
    justify-content: space-between;
    gap: 16px;
    padding: 16px 0 18px;
    border-bottom: 1px solid #ffffff0f;
    margin-bottom: 20px;
}
.pe-wordmark { display: flex; align-items: center; gap: 14px; }
.pe-subtitle {
    font-family: 'DM Mono', monospace;
    font-size: 9px; color: #56566a;
    letter-spacing: 0.16em; text-transform: uppercase;
    margin-top: 10px;
}
.pe-meta {
    font-family: 'DM Mono', monospace;
    font-size: 10px; color: #56566a;
    letter-spacing: 0.1em; text-transform: uppercase;
    text-align: right;
    white-space: nowrap;
}
.pe-meta span { color: #ff9000; }

.ph-logo-fallback {
    font-family: 'Syne', sans-serif;
    font-size: 28px;
    font-weight: 800;
    letter-spacing: -0.03em;
    color: #f0f0f5;
}

.ph-game-card {
    transition: border-color 0.15s ease, background 0.15s ease;
}
.ph-game-card:hover {
    border-color: #ffffff1f !important;
    background: #181822 !important;
}

/* Slate game card (matchup rows, market strip, footer action) */
.stApp [class*="st-key-gamecard_"] {
    position: relative;
    background: linear-gradient(180deg, var(--ph-surface) 0%, var(--ph-panel) 100%);
    border: 1px solid #ffffff12;
    border-radius: 10px;
    overflow: hidden;
    padding: 0 !important;
    transition: border-color 0.18s ease, box-shadow 0.18s ease, transform 0.18s ease;
}
.stApp [class*="st-key-gamecard_"]:hover {
    border-color: #ff900055;
    box-shadow: 0 12px 30px #00000055, 0 0 0 1px #ff900014;
    transform: translateY(-1px);
}
.stApp [class*="st-key-gamecard_"]::before {
    content: "";
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 1px;
    background: linear-gradient(90deg, #ff9000cc 0%, #ff900055 24%, #ffffff12 62%, transparent 100%);
    z-index: 3;
}
.stApp [class*="st-key-gamecard_"] [data-testid="stMarkdownContainer"] {
    margin: 0 !important;
}
.ph-card-aura {
    position: absolute;
    top: -110px; left: -80px;
    width: 250px; height: 250px;
    border-radius: 50%;
    background: radial-gradient(closest-side, #ff900026, transparent 72%);
    pointer-events: none;
}
.ph-card-watermark {
    position: absolute;
    top: 36px; right: -22px;
    width: 188px; height: 188px;
    color: #ffffff;
    opacity: 0.055;
    pointer-events: none;
}
.ph-card-watermark-nba,
.ph-card-watermark-nfl,
.ph-card-watermark-nhl {
    background-position: center;
    background-repeat: no-repeat;
    background-size: contain;
    filter: invert(1) brightness(1.4);
}
/* The puck asset has an opaque white background; screen drops it on dark cards. */
.ph-card-watermark-nhl { mix-blend-mode: screen; }
.ph-card-meta {
    position: relative;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    padding: 9px 16px 3px;
}
.ph-meta-item {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    font-family: var(--ph-sans);
    font-size: 9px;
    font-weight: 600;
    color: #c8c8d4;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    white-space: nowrap;
}
.ph-meta-item svg { width: 12px; height: 12px; color: var(--ph-dim); flex-shrink: 0; }
.ph-meta-date { color: var(--ph-text); }
.ph-live-badge {
    font-family: 'DM Mono', monospace;
    font-size: 8px;
    font-weight: 700;
    letter-spacing: 0.08em;
    color: var(--ph-danger);
    background: #ef444418;
    border: 1px solid #ef444440;
    padding: 1px 5px;
    border-radius: 3px;
    margin-left: 2px;
}
.ph-team {
    position: relative;
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 7px 16px;
}
.ph-team-logo {
    position: relative;
    flex: 0 0 44px;
    width: 44px; height: 44px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    background: radial-gradient(circle at 50% 35%, #252534 0%, #12121a 75%);
    border: 1px solid #ffffff18;
    box-shadow: inset 0 1px 0 #ffffff12;
}
.ph-team-logo img {
    width: 34px; height: 34px;
    object-fit: contain;
    filter: drop-shadow(0 2px 4px #00000088);
}
.ph-team-id { flex: 1; min-width: 0; }
.ph-team-abbr {
    font-family: var(--ph-sans);
    font-size: 9px;
    font-weight: 600;
    color: var(--ph-dim);
    letter-spacing: 0.1em;
    text-transform: uppercase;
    line-height: 1.35;
}
.ph-team-name {
    font-family: var(--ph-sans);
    font-size: 18px;
    font-weight: 700;
    line-height: 1.1;
    letter-spacing: -0.015em;
    color: var(--ph-text);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}
.ph-team-divider {
    height: 1px;
    background: #ffffff0a;
    margin: 0 16px;
}
.ph-side {
    flex-shrink: 0;
    font-family: var(--ph-sans);
    font-size: 8px;
    font-weight: 600;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    padding: 4px 8px;
    border-radius: 5px;
    border: 1px solid transparent;
}
.ph-side-away {
    background: #1e1e2a;
    border-color: #ffffff1a;
    color: var(--ph-muted);
}
.ph-side-home {
    background: #3b82f61f;
    border-color: #3b82f64d;
    color: #8fb7ff;
}
.ph-market {
    position: relative;
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    margin: 6px 16px 0;
    padding: 8px 0 10px;
    border-top: 1px solid #ffffff0f;
}
.ph-market-cell {
    padding: 0 14px;
    border-left: 1px solid #ffffff0f;
    min-width: 0;
}
.ph-market-cell:first-child { border-left: none; padding-left: 0; }
.ph-market-label {
    font-family: 'DM Mono', monospace;
    font-size: 8px;
    color: var(--ph-dim);
    letter-spacing: 0.1em;
    text-transform: uppercase;
}
.ph-market-value {
    font-family: var(--ph-sans);
    font-size: 14px;
    font-weight: 700;
    color: var(--ph-text);
    letter-spacing: 0.005em;
    margin-top: 3px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}
.stApp [class*="st-key-gamefooter_"] {
    padding: 7px 16px 9px !important;
    align-items: center !important;
    gap: 8px !important;
    border-top: 1px solid #ffffff0f;
    position: relative;
}
.stApp [class*="st-key-gamefooter_"] [data-testid="stMarkdownContainer"] p { margin: 0 !important; }
.ph-venue {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    font-family: var(--ph-sans);
    font-size: 11px;
    font-weight: 500;
    color: var(--ph-muted);
    letter-spacing: 0.01em;
    min-width: 0;
}
.ph-venue svg { width: 13px; height: 13px; color: var(--ph-dim); flex-shrink: 0; }
.stApp [class*="st-key-gamefooter_"] [data-testid="stButton"] {
    display: flex;
    justify-content: flex-end;
}
.stApp [class*="st-key-gamefooter_"] [data-testid="stButton"] button {
    width: auto !important;
    height: 30px !important;
    min-height: 30px !important;
    padding: 0 14px !important;
    font-family: var(--ph-sans) !important;
    font-size: 11px !important;
    font-weight: 700 !important;
    letter-spacing: 0.01em !important;
    text-transform: none !important;
    background: linear-gradient(180deg, #ff9f1a 0%, #ff8500 100%) !important;
    border: 1px solid #ffb347 !important;
    color: #170c00 !important;
    border-radius: 8px !important;
    box-shadow: 0 4px 14px #ff900040, inset 0 1px 0 #ffffff40 !important;
}
.stApp [class*="st-key-gamefooter_"] [data-testid="stButton"] button:hover {
    background: linear-gradient(180deg, #ffab33 0%, #ff9000 100%) !important;
    border-color: #ffc266 !important;
    color: #170c00 !important;
    box-shadow: 0 6px 18px #ff900060, inset 0 1px 0 #ffffff55 !important;
}

/* Player trend card */
.stApp .ph-trend-card {
    position: relative;
    display: flex;
    align-items: center;
    gap: 16px;
    margin-bottom: 10px;
    padding: 13px 18px 14px;
    background: linear-gradient(145deg, #1b1b27 0%, var(--ph-panel) 55%, #0e0e15 100%);
    border: 1px solid #ffffff0f;
    border-radius: 12px;
    overflow: hidden;
    transition: border-color 0.18s ease, box-shadow 0.18s ease, transform 0.18s ease;
}
.stApp .ph-trend-card:hover {
    border-color: #ff900055;
    box-shadow: 0 12px 28px #00000055, 0 0 0 1px #ff900014;
    transform: translateY(-1px);
}
.stApp .ph-trend-card::before {
    content: "";
    position: absolute;
    inset: 0;
    border-radius: 12px;
    padding: 1px;
    background: linear-gradient(135deg, #ff9000b3 0%, #ff900014 22%, #ffffff10 55%, #ff900033 100%);
    -webkit-mask: linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0);
    -webkit-mask-composite: xor;
    mask: linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0);
    mask-composite: exclude;
    pointer-events: none;
    z-index: 2;
}
.ph-trend-aura {
    position: absolute;
    inset: 0;
    z-index: 0;
    pointer-events: none;
    background:
        radial-gradient(130px 130px at 4% 18%, #ff90002e, transparent 70%),
        radial-gradient(160px 160px at 98% 100%, #ff90001f, transparent 72%);
}
.ph-trend-avatar {
    position: relative;
    flex: 0 0 66px;
    width: 66px;
    height: 66px;
    border-radius: 50%;
    overflow: hidden;
    background: radial-gradient(circle at 50% 35%, #272736 0%, #12121a 78%);
    border: 1px solid #ffffff22;
    box-shadow: 0 8px 18px #00000066, inset 0 1px 0 #ffffff18;
    z-index: 1;
}
.ph-trend-avatar img {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    object-fit: cover;
}
.ph-trend-initials {
    position: absolute;
    inset: 0;
    display: flex;
    align-items: center;
    justify-content: center;
    font-family: 'DM Mono', monospace;
    font-size: 14px;
    color: var(--ph-muted);
}
.ph-trend-body {
    position: relative;
    z-index: 1;
    flex: 1;
    min-width: 0;
}
.ph-trend-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
}
.ph-trend-id {
    display: flex;
    align-items: baseline;
    gap: 10px;
    min-width: 0;
    flex-wrap: wrap;
}
.ph-trend-name {
    font-family: var(--ph-sans);
    font-size: 19px;
    font-weight: 700;
    letter-spacing: -0.015em;
    line-height: 1.15;
    color: var(--ph-text);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}
.ph-trend-meta {
    font-family: var(--ph-sans);
    font-size: 11px;
    font-weight: 500;
    letter-spacing: 0.02em;
    color: var(--ph-muted);
    white-space: nowrap;
}
.ph-trend-status {
    flex-shrink: 0;
    font-family: var(--ph-sans);
    font-size: 8px;
    font-weight: 700;
    letter-spacing: 0.09em;
    text-transform: uppercase;
    padding: 3px 9px;
    border-radius: 999px;
    border: 1px solid transparent;
    white-space: nowrap;
}
.ph-trend-sub {
    display: flex;
    align-items: center;
    gap: 10px;
    margin-top: 4px;
    flex-wrap: wrap;
}
.ph-trend-market {
    font-family: var(--ph-sans);
    font-size: 12px;
    font-weight: 800;
    letter-spacing: 0.04em;
    text-transform: uppercase;
    color: var(--ph-accent);
}

/* Signal pill: compact badge built from the neon badge set.
   Text stays live; only the icon plate is raster. */
.ph-trend-signal {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 2px 10px 2px 3px;
    border-radius: 999px;
    border: 1px solid currentColor;
    font-family: var(--ph-sans);
    font-size: 9px;
    font-weight: 800;
    letter-spacing: 0.09em;
    line-height: 1;
    text-transform: uppercase;
    white-space: nowrap;
    box-shadow: 0 0 10px -5px currentColor, inset 0 1px 0 #ffffff14;
}
.ph-trend-signal span.ph-trend-signal-text { padding-right: 1px; }
.ph-trend-signal.is-over {
    color: #59f466;
    border-color: #59f46659;
    background: linear-gradient(180deg, #59f4661f, #59f4660a);
}
.ph-trend-signal.is-under {
    color: #ed2d42;
    border-color: #ed2d4259;
    background: linear-gradient(180deg, #ed2d421f, #ed2d420a);
}
.ph-trend-signal.is-watch {
    color: #fa9f09;
    border-color: #fa9f0959;
    background: linear-gradient(180deg, #fa9f091f, #fa9f090a);
}
.ph-trend-signal.is-streak-over {
    color: #36a0f1;
    border-color: #36a0f159;
    background: linear-gradient(180deg, #36a0f11f, #36a0f10a);
}
.ph-trend-signal.is-streak-under {
    color: var(--ph-purple);
    border-color: #a855f759;
    background: linear-gradient(180deg, #a855f71f, #a855f70a);
}
.ph-signal-ic {
    position: relative;
    flex: 0 0 18px;
    width: 18px;
    height: 18px;
    border-radius: 6px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    background-position: center;
    background-size: contain;
    background-repeat: no-repeat;
}
.ph-signal-ic svg {
    width: 10.5px;
    height: 10.5px;
    display: block;
    filter: drop-shadow(0 0 3px currentColor);
}
.ph-signal-ic svg path { stroke-width: 3; }
/* CSS-drawn streak plate, matching the raster badges' glass fill + rim. */
.ph-signal-ic.is-drawn {
    flex: 0 0 15px;
    width: 15px;
    height: 15px;
    margin: 0 1.5px;
    border-radius: 6px;
    background-color: #0b0b14;
    background-image: radial-gradient(120% 95% at 50% 20%, #ffffff30 0%, #ffffff00 64%);
}
.ph-signal-ic.is-drawn.is-streak-over {
    box-shadow: 0 0 7px -2px #36a0f1, inset 0 0 0 1px #36a0f1a6, inset 0 1px 0 #ffffff38;
}
.ph-signal-ic.is-drawn.is-streak-under {
    box-shadow: 0 0 7px -2px #a855f7, inset 0 0 0 1px #a855f7a6, inset 0 1px 0 #ffffff38;
}
.ph-trend-metrics {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    margin-top: 9px;
}
.ph-trend-metric {
    display: inline-flex;
    align-items: baseline;
    gap: 6px;
    padding: 0 12px;
    border-left: 1px solid #ffffff12;
}
.ph-trend-metric:first-child {
    border-left: none;
    padding-left: 0;
}
.ph-trend-metric-label {
    font-family: var(--ph-sans);
    font-size: 10px;
    font-weight: 500;
    letter-spacing: 0.01em;
    color: var(--ph-dim);
}
.ph-trend-metric-value {
    font-family: var(--ph-sans);
    font-size: 14px;
    font-weight: 700;
    letter-spacing: -0.01em;
    color: var(--ph-text);
}
.ph-trend-metric-value.is-accent { color: var(--ph-accent); }
.ph-trend-metric-value.is-good {
    color: #6ef0a0;
    background: #22c55e1f;
    border: 1px solid #22c55e38;
    border-radius: 5px;
    padding: 1px 6px;
}
.ph-trend-metric-value.is-bad {
    color: #ff8b8b;
    background: #ef44441a;
    border: 1px solid #ef444438;
    border-radius: 5px;
    padding: 1px 6px;
}
.ph-trend-reason {
    font-family: var(--ph-sans);
    font-size: 10px;
    line-height: 1.45;
    color: var(--ph-dim);
    margin-top: 7px;
}

/* Matchup stat bars */
.ph-stat-panel {
    position: relative;
    padding: 0 16px 12px;
}
.ph-stat-panel::before {
    content: "";
    position: absolute;
    inset: 2px 10px 4px;
    border-radius: 12px;
    background:
        radial-gradient(60% 130% at 0% 50%, #ff900010, transparent 62%),
        radial-gradient(60% 130% at 100% 50%, #3b82f60c, transparent 62%);
    pointer-events: none;
}
.ph-stat-legend {
    position: relative;
    z-index: 1;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    margin-bottom: 12px;
}
.ph-stat-legend-team {
    display: flex;
    align-items: center;
    gap: 7px;
    min-width: 0;
}
.ph-stat-legend-team-home { justify-content: flex-end; }
.ph-stat-legend-abbr {
    font-family: 'DM Mono', monospace;
    font-size: 9px;
    color: var(--ph-muted);
    letter-spacing: 0.08em;
    text-transform: uppercase;
}
.ph-stat-legend-center {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    flex: 1;
    min-width: 0;
}
.ph-stat-legend-text {
    font-family: 'DM Mono', monospace;
    font-size: 9px;
    color: #d8d8e4;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    white-space: nowrap;
}
.ph-stat-legend-line {
    display: block;
    height: 1px;
    width: min(70px, 14vw);
}
.ph-stat-legend-line-left {
    background: linear-gradient(90deg, transparent, var(--away-border, #ff900088));
}
.ph-stat-legend-line-right {
    background: linear-gradient(90deg, var(--home-border, #ff900088), transparent);
}
.ph-stat-row {
    position: relative;
    z-index: 1;
    display: grid;
    grid-template-columns: 58px minmax(0, 1fr) 96px minmax(0, 1fr) 58px;
    align-items: center;
    gap: 10px;
    margin-bottom: 9px;
}
.ph-stat-row:last-child { margin-bottom: 0; }
.ph-stat-val {
    font-family: 'DM Mono', monospace;
    font-size: 12px;
    font-weight: 700;
    color: var(--ph-muted);
    letter-spacing: 0.01em;
    white-space: nowrap;
}
.ph-stat-val-away { text-align: right; }
.ph-stat-val-home { text-align: left; }
.ph-stat-val.is-win {
    color: #ffb347;
    text-shadow: 0 0 10px #ff900066;
}
.ph-stat-val-away.is-win {
    color: var(--away-tone, #ffb347);
    text-shadow: 0 0 10px var(--away-glow, #ff900066);
}
.ph-stat-val-home.is-win {
    color: var(--home-tone, #ffb347);
    text-shadow: 0 0 10px var(--home-glow, #ff900066);
}
.ph-stat-track {
    position: relative;
    height: 12px;
    border-radius: 999px;
    background: linear-gradient(180deg, #08080d 0%, #16161f 100%);
    border: 1px solid #ffffff0d;
    box-shadow: inset 0 2px 5px #000000dd, 0 1px 0 #ffffff08;
}
.ph-stat-fill {
    position: absolute;
    top: 0;
    bottom: 0;
    border-radius: 999px;
    transition: width 0.35s ease;
}
.ph-stat-fill-away { right: 0; }
.ph-stat-fill-home { left: 0; }
.ph-stat-fill.is-neutral {
    background: linear-gradient(180deg, #62627a 0%, #35353f 100%);
    box-shadow: inset 0 1px 0 #ffffff33;
}
.ph-stat-fill.is-win {
    background: linear-gradient(180deg, #ffc266 0%, #ff9000 55%, #e07000 100%);
    box-shadow: 0 0 10px #ff900099, 0 0 20px #ff900044, inset 0 1px 0 #ffffffaa;
}
.ph-stat-fill-away.is-win {
    background: linear-gradient(
        180deg,
        var(--away-light, #ffc266) 0%,
        var(--away-tone, #ff9000) 55%,
        var(--away-dark, #e07000) 100%
    );
    box-shadow: 0 0 10px var(--away-glow, #ff900099),
        0 0 20px var(--away-soft, #ff900044), inset 0 1px 0 #ffffffaa;
}
.ph-stat-fill-home.is-win {
    background: linear-gradient(
        180deg,
        var(--home-light, #ffc266) 0%,
        var(--home-tone, #ff9000) 55%,
        var(--home-dark, #e07000) 100%
    );
    box-shadow: 0 0 10px var(--home-glow, #ff900099),
        0 0 20px var(--home-soft, #ff900044), inset 0 1px 0 #ffffffaa;
}
.ph-stat-fill::after {
    content: "";
    position: absolute;
    left: 8%;
    right: 8%;
    top: 2px;
    height: 3px;
    border-radius: 999px;
    background: #ffffff55;
    filter: blur(0.4px);
}
.ph-stat-fill.is-neutral::after { background: #ffffff22; }
.ph-stat-fill.is-win::before {
    content: "";
    position: absolute;
    top: 50%;
    width: 13px;
    height: 13px;
    border-radius: 50%;
    transform: translateY(-50%);
    background: radial-gradient(circle at 40% 35%, #fff3d6, #ffb347 45%, #ff9000 70%);
    box-shadow: 0 0 10px #ff9000, 0 0 22px #ff9000aa;
}
.ph-stat-fill-away.is-win::before {
    right: -4px;
    background: radial-gradient(
        circle at 40% 35%,
        #ffffff,
        var(--away-light, #ffb347) 40%,
        var(--away-tone, #ff9000) 78%
    );
    box-shadow: 0 0 10px var(--away-tone, #ff9000),
        0 0 22px var(--away-glow, #ff9000aa);
}
.ph-stat-fill-home.is-win::before {
    left: -4px;
    background: radial-gradient(
        circle at 40% 35%,
        #ffffff,
        var(--home-light, #ffb347) 40%,
        var(--home-tone, #ff9000) 78%
    );
    box-shadow: 0 0 10px var(--home-tone, #ff9000),
        0 0 22px var(--home-glow, #ff9000aa);
}
.ph-stat-label {
    justify-self: center;
    font-family: 'DM Mono', monospace;
    font-size: 9px;
    font-weight: 600;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: #d8d8e4;
    background: linear-gradient(180deg, #1e1e2a 0%, #12121a 100%);
    border: 1px solid #ffffff18;
    border-radius: 999px;
    padding: 5px 11px;
    min-width: 88px;
    text-align: center;
    white-space: nowrap;
    box-shadow: 0 2px 8px #00000088, inset 0 1px 0 #ffffff14;
}

/* Game script panel (pace / projection / blowout risk) */
.ph-script-panel {
    position: relative;
    z-index: 1;
    margin: 12px 14px 0;
    padding: 11px 12px;
    border-radius: 10px;
    border: 1px solid #ffffff0f;
    background: #101017;
}
.ph-script-head {
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    gap: 10px;
}
.ph-script-title {
    font-family: 'DM Mono', monospace;
    font-size: 8px;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: var(--ph-dim);
}
.ph-script-note {
    font-family: 'DM Mono', monospace;
    font-size: 8px;
    color: var(--ph-dim);
    text-align: right;
}
.ph-script-panel .ph-prop-metrics { margin-top: 8px; }

/* Matchup card shell */
.ph-matchup-card {
    position: relative;
    overflow: hidden;
    margin-bottom: 12px;
    border-radius: 14px;
    border: 1px solid #ffffff12;
    background:
        radial-gradient(320px 190px at 0% 0%, var(--away-soft, #38bdf81f), transparent 66%),
        radial-gradient(320px 190px at 100% 0%, var(--home-soft, #ff90001f), transparent 66%),
        linear-gradient(160deg, #181822 0%, #101016 55%, #0b0b11 100%);
    box-shadow: 0 12px 30px #00000055, inset 0 1px 0 #ffffff10;
    font-family: var(--ph-sans);
}
.ph-matchup-card::before {
    content: "";
    position: absolute;
    inset: 0;
    border-radius: 14px;
    padding: 1px;
    background: linear-gradient(135deg, var(--away-border, #38bdf885) 0%, #ffffff10 28%, var(--home-border, #ff900085) 100%);
    -webkit-mask: linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0);
    -webkit-mask-composite: xor;
    mask: linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0);
    mask-composite: exclude;
    pointer-events: none;
    z-index: 2;
}

/* Form tiles */
.ph-form-grid {
    position: relative;
    z-index: 1;
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 8px;
    padding: 12px 16px;
}
.ph-form-tile {
    position: relative;
    overflow: hidden;
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 10px 12px;
    border-radius: 11px;
    border: 1px solid var(--tone-border);
    background: linear-gradient(125deg, var(--tone-soft) 0%, #12121a 58%, #0d0d13 100%);
    box-shadow: inset 0 1px 0 #ffffff18, 0 6px 16px #00000055, 0 0 14px var(--tone-soft);
    transition: border-color 0.18s ease, box-shadow 0.18s ease;
}
.ph-form-tile:hover {
    border-color: var(--tone);
    box-shadow: inset 0 1px 0 #ffffff1f, 0 8px 20px #00000066, 0 0 14px var(--tone-soft);
}
.ph-form-away { --tone: #38bdf8; --tone-soft: #38bdf82e; --tone-border: #38bdf866; }
.ph-form-home { --tone: #ff9000; --tone-soft: #ff90002e; --tone-border: #ff900066; }
.ph-form-logo {
    flex: 0 0 40px;
    width: 40px;
    height: 40px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    background: radial-gradient(circle at 50% 35%, #252534 0%, #111119 78%);
    border: 1px solid var(--tone-border);
    box-shadow: 0 4px 10px #00000066, inset 0 1px 0 #ffffff18;
}
.ph-form-main { flex: 1; min-width: 0; }
.ph-form-team {
    display: flex;
    align-items: center;
    gap: 6px;
    font-family: 'DM Mono', monospace;
    font-size: 10px;
    font-weight: 600;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #d8d8e4;
}
.ph-form-l5 { font-size: 8px; color: var(--ph-dim); letter-spacing: 0.06em; }
.ph-form-record {
    font-family: var(--ph-sans);
    font-size: 20px;
    font-weight: 700;
    letter-spacing: -0.01em;
    color: var(--ph-text);
    line-height: 1.15;
}
.ph-form-right { text-align: right; flex-shrink: 0; }
.ph-form-pf {
    font-family: var(--ph-sans);
    font-size: 16px;
    font-weight: 700;
    color: var(--ph-text);
    line-height: 1.15;
}
.ph-form-pf span,
.ph-form-pa span {
    font-family: 'DM Mono', monospace;
    font-size: 8px;
    font-weight: 500;
    color: var(--ph-dim);
    margin-left: 3px;
    letter-spacing: 0.06em;
}
.ph-form-pa {
    font-family: var(--ph-sans);
    font-size: 11px;
    font-weight: 500;
    color: var(--ph-muted);
    margin-top: 2px;
}

/* Last meetings */
.ph-h2h { position: relative; z-index: 1; padding: 14px 16px 2px; }
.ph-h2h-title {
    display: flex;
    align-items: center;
    gap: 8px;
    font-family: var(--ph-sans);
    font-size: 13px;
    font-weight: 700;
    letter-spacing: 0.04em;
    text-transform: uppercase;
    color: var(--ph-text);
    margin-bottom: 8px;
}
.ph-h2h-title::before {
    content: "";
    width: 3px;
    height: 14px;
    border-radius: 2px;
    background: var(--ph-accent);
    box-shadow: 0 0 8px #ff900088;
}
.ph-h2h-row {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 9px 12px;
    margin-bottom: 7px;
    border-radius: 10px;
    border: 1px solid #ffffff10;
    background: linear-gradient(120deg, #1a1a24 0%, #111119 60%, #0d0d13 100%);
    box-shadow: inset 0 1px 0 #ffffff0f;
    transition: border-color 0.18s ease, box-shadow 0.18s ease;
}
.ph-h2h-row:hover {
    border-color: #ff900055;
    box-shadow: inset 0 1px 0 #ffffff14, 0 6px 16px #00000055;
}
.ph-h2h-date {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    font-family: 'DM Mono', monospace;
    font-size: 9px;
    color: var(--ph-muted);
    min-width: 92px;
    white-space: nowrap;
}
.ph-h2h-date svg { width: 11px; height: 11px; color: var(--ph-dim); flex-shrink: 0; }
.ph-h2h-match {
    flex: 1;
    min-width: 0;
    font-family: var(--ph-sans);
    font-size: 11px;
    font-weight: 600;
    color: #d8d8e4;
    letter-spacing: 0.02em;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}
.ph-h2h-score {
    font-family: 'DM Mono', monospace;
    font-size: 11px;
    font-weight: 700;
    color: var(--ph-text);
    background: #0a0a10;
    border: 1px solid #ffffff14;
    border-radius: 999px;
    padding: 3px 10px;
    white-space: nowrap;
}
.ph-h2h-winner {
    font-family: 'DM Mono', monospace;
    font-size: 9px;
    font-weight: 700;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    color: var(--ph-accent);
    background: #ff900018;
    border: 1px solid #ff900040;
    border-radius: 999px;
    padding: 3px 9px;
    white-space: nowrap;
}
.ph-h2h-note {
    margin-left: auto;
    padding-left: 10px;
    border-left: 1px solid #ffffff10;
    font-family: 'DM Mono', monospace;
    font-size: 9px;
    color: var(--ph-dim);
    letter-spacing: 0.08em;
    text-transform: uppercase;
    white-space: nowrap;
}
.ph-h2h-empty {
    padding: 10px 12px;
    border-radius: 10px;
    border: 1px solid #ffffff0a;
    background: #0d0d14;
    font-family: var(--ph-sans);
    font-size: 11px;
    color: var(--ph-dim);
}

/* Favorite / model lean */
.ph-lean-card {
    position: relative;
    z-index: 1;
    overflow: hidden;
    margin: 12px 16px 12px;
    padding: 8px 14px;
    border-radius: 12px;
    border: 1px solid #ff900040;
    background:
        radial-gradient(240px 120px at 100% 0%, #ff900016, transparent 68%),
        linear-gradient(145deg, #1b1b26 0%, #101017 60%, #0c0c12 100%);
    box-shadow: 0 0 0 1px #ff900014, 0 8px 22px #00000055, inset 0 1px 0 #ffffff14;
}
.ph-lean-row {
    display: grid;
    grid-template-columns: minmax(120px, 180px) 1px minmax(0, 1fr);
    align-items: center;
    gap: 14px;
    padding: 9px 0;
}
.ph-lean-row + .ph-lean-row { border-top: 1px solid #ffffff0a; }
.ph-lean-left { display: flex; flex-direction: column; gap: 5px; min-width: 0; }
.ph-lean-head {
    display: flex;
    align-items: center;
    gap: 6px;
    font-family: 'DM Mono', monospace;
    font-size: 8px;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: var(--ph-dim);
}
.ph-lean-head svg {
    width: 12px;
    height: 12px;
    color: var(--lean-tone, var(--ph-accent));
    flex-shrink: 0;
}
.ph-lean-pill {
    align-self: flex-start;
    font-family: 'DM Mono', monospace;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    border-radius: 999px;
    padding: 3px 11px;
    border: 1px solid;
    white-space: nowrap;
}
.ph-lean-pill-market {
    color: #ffb347;
    border-color: #ff900066;
    background: #ff90001a;
    box-shadow: 0 0 10px #ff90001f;
}
.ph-lean-pill-model {
    color: #8fb7ff;
    border-color: #3b82f666;
    background: #3b82f61a;
    box-shadow: 0 0 10px #3b82f61f;
}
.ph-lean-divider {
    width: 1px;
    align-self: stretch;
    background: linear-gradient(180deg, transparent, #ffffff1a, transparent);
}
.ph-lean-detail {
    font-family: var(--ph-sans);
    font-size: 11px;
    line-height: 1.55;
    color: #b9b9c8;
    min-width: 0;
}

/* Data note */
.ph-note {
    position: relative;
    z-index: 1;
    margin: 0 16px 12px;
    padding: 8px 11px;
    border-radius: 10px;
    border: 1px solid #f59e0b28;
    background: linear-gradient(120deg, #f59e0b12, #0d0d14 70%);
    font-family: 'DM Mono', monospace;
    font-size: 9px;
    line-height: 1.5;
    color: #c79a3c;
}

/* Game odds card */
.ph-odds-card {
    position: relative;
    height: 100%;
    overflow: hidden;
    padding: 16px;
    border-radius: 14px;
    border: 1px solid #ffffff12;
    background:
        radial-gradient(320px 190px at 100% 0%, #ff900020, transparent 66%),
        radial-gradient(260px 160px at 0% 100%, #38bdf812, transparent 66%),
        linear-gradient(160deg, #181822 0%, #101016 55%, #0b0b11 100%);
    box-shadow: 0 12px 30px #00000055, inset 0 1px 0 #ffffff10;
    font-family: var(--ph-sans);
}
.ph-odds-card::before {
    content: "";
    position: absolute;
    inset: 0;
    border-radius: 14px;
    padding: 1px;
    background: linear-gradient(135deg, #ff900085 0%, #ffffff10 32%, #38bdf866 100%);
    -webkit-mask: linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0);
    -webkit-mask-composite: xor;
    mask: linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0);
    mask-composite: exclude;
    pointer-events: none;
    z-index: 2;
}
.ph-odds-header {
    position: relative;
    z-index: 1;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
}
.ph-odds-title {
    display: flex;
    align-items: center;
    gap: 9px;
    font-family: var(--ph-sans);
    font-size: 18px;
    font-weight: 800;
    font-style: italic;
    letter-spacing: 0.03em;
    text-transform: uppercase;
    color: var(--ph-text);
}
.ph-odds-bar {
    width: 4px;
    height: 18px;
    border-radius: 2px;
    background: var(--ph-accent);
    box-shadow: 0 0 10px #ff900099;
}
/* Prediction markets panel: same shell as the game odds card so the two
   columns read as siblings. The iframe cannot live inside a markdown div, so
   the shell is applied to the Streamlit container instead. */
.stApp [class*="st-key-pred_markets_panel"] {
    position: relative;
    height: 100%;
    overflow: hidden;
    padding: 16px;
    border-radius: 14px;
    border: 1px solid #ffffff12;
    background:
        radial-gradient(320px 190px at 100% 0%, #ff900020, transparent 66%),
        radial-gradient(260px 160px at 0% 100%, #38bdf812, transparent 66%),
        linear-gradient(160deg, #181822 0%, #101016 55%, #0b0b11 100%);
    box-shadow: 0 12px 30px #00000055, inset 0 1px 0 #ffffff10;
    font-family: var(--ph-sans);
}
.stApp [class*="st-key-pred_markets_panel"]::before {
    content: "";
    position: absolute;
    inset: 0;
    border-radius: 14px;
    padding: 1px;
    background: linear-gradient(135deg, #ff900085 0%, #ffffff10 32%, #38bdf866 100%);
    -webkit-mask: linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0);
    -webkit-mask-composite: xor;
    mask: linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0);
    mask-composite: exclude;
    pointer-events: none;
    z-index: 2;
}
.stApp [class*="st-key-pred_markets_panel"] .ph-odds-header { margin-bottom: 12px; }
.stApp [class*="st-key-pred_markets_panel"] iframe {
    border-radius: 10px;
    border: 1px solid #ffffff10;
}
.ph-odds-books {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 5px 10px;
    border-radius: 999px;
    border: 1px solid #ff900055;
    background: #ff900014;
    color: var(--ph-accent);
    font-family: 'DM Mono', monospace;
    font-size: 9px;
    font-weight: 700;
    letter-spacing: 0.08em;
    white-space: nowrap;
    box-shadow: 0 0 12px #ff90001f;
}
.ph-odds-books svg { width: 13px; height: 13px; }

.ph-odds-grid {
    position: relative;
    z-index: 1;
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 9px;
    margin-top: 12px;
}
.ph-odds-panel {
    position: relative;
    overflow: hidden;
    padding: 10px 12px;
    border-radius: 11px;
    border: 1px solid #ff90003d;
    background:
        radial-gradient(180px 110px at 100% 0%, #ff900018, transparent 68%),
        linear-gradient(145deg, #1c1c27 0%, #101017 62%, #0c0c12 100%);
    box-shadow: inset 0 1px 0 #ffffff14, 0 6px 18px #00000055;
    transition: border-color 0.18s ease, box-shadow 0.18s ease;
}
.ph-odds-panel:hover {
    border-color: #ff900066;
    box-shadow: inset 0 1px 0 #ffffff1a, 0 8px 20px #00000066, 0 0 14px #ff90001f;
}
.ph-odds-panel.is-total { margin-top: 9px; border-color: #ff90004d; }
.ph-odds-panel.is-spread { border-color: #3b82f655; }
.ph-odds-panel.is-spread:hover {
    border-color: #3b82f699;
    box-shadow: inset 0 1px 0 #ffffff1a, 0 8px 20px #00000066, 0 0 14px #3b82f626;
}
.ph-odds-head {
    display: flex;
    align-items: center;
    gap: 7px;
    margin-bottom: 6px;
    font-family: var(--ph-sans);
    font-size: 11px;
    font-weight: 800;
    font-style: italic;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: var(--ph-text);
}
.ph-odds-head svg { width: 15px; height: 15px; color: var(--ph-accent); flex-shrink: 0; }
.ph-odds-line {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    padding: 5px 0;
    border-top: 1px solid #ffffff0a;
}
.ph-odds-line:first-of-type { border-top: none; }
.ph-odds-label {
    font-family: var(--ph-sans);
    font-size: 11px;
    font-weight: 600;
    color: #b9b9c8;
}
.ph-odds-pill {
    font-family: 'DM Mono', monospace;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.02em;
    padding: 4px 9px;
    border-radius: 7px;
    border: 1px solid;
    background: #0a0a10;
    white-space: nowrap;
}
.ph-odds-pill.is-green {
    color: #7ef0a6;
    border-color: #22c55e55;
    background: #22c55e12;
    box-shadow: 0 0 10px #22c55e22, inset 0 1px 0 #ffffff12;
}
.ph-odds-pill.is-red {
    color: #ff9b9b;
    border-color: #ef444455;
    background: #ef444412;
    box-shadow: 0 0 10px #ef444422, inset 0 1px 0 #ffffff12;
}
.ph-odds-pill.is-blue {
    color: #cfe0ff;
    border-color: #3b82f655;
    background: #3b82f612;
    box-shadow: 0 0 10px #3b82f61f, inset 0 1px 0 #ffffff12;
}
.ph-odds-pill.is-neutral {
    color: #9090a8;
    border-color: #ffffff1a;
    background: #0d0d14;
}
.ph-total-row {
    display: flex;
    align-items: center;
    gap: 10px;
    flex-wrap: wrap;
}
.ph-total-divider {
    width: 1px;
    align-self: stretch;
    min-height: 22px;
    background: linear-gradient(180deg, transparent, #ffffff1a, transparent);
}
.ph-total-fair {
    display: flex;
    align-items: center;
    gap: 8px;
    margin-left: auto;
}
.ph-total-fair-label {
    font-family: var(--ph-sans);
    font-size: 10px;
    font-weight: 600;
    color: var(--ph-muted);
}

.ph-odds-subhead {
    position: relative;
    z-index: 1;
    display: flex;
    align-items: center;
    gap: 8px;
    margin: 14px 0 8px;
    font-family: var(--ph-sans);
    font-size: 12px;
    font-weight: 800;
    font-style: italic;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: var(--ph-text);
}
.ph-odds-subhead::before {
    content: "";
    width: 3px;
    height: 13px;
    border-radius: 2px;
    background: var(--ph-accent);
    box-shadow: 0 0 8px #ff900088;
}
.ph-book-head {
    position: relative;
    z-index: 1;
    display: grid;
    grid-template-columns: minmax(108px, 1.2fr) repeat(3, minmax(0, 1fr));
    gap: 6px;
    padding: 0 8px 6px;
    border-bottom: 1px solid #ffffff10;
    margin-bottom: 6px;
}
.ph-book-head-cell {
    display: flex;
    align-items: center;
    gap: 5px;
    font-family: 'DM Mono', monospace;
    font-size: 8px;
    color: var(--ph-dim);
    letter-spacing: 0.06em;
    text-transform: uppercase;
    white-space: nowrap;
}
.ph-book-head-cell svg { width: 11px; height: 11px; flex-shrink: 0; }
.ph-book-list {
    position: relative;
    z-index: 1;
    display: flex;
    flex-direction: column;
    gap: 5px;
    max-height: 268px;
    overflow-y: auto;
    padding-right: 2px;
}
.ph-book-list::-webkit-scrollbar { width: 6px; }
.ph-book-list::-webkit-scrollbar-track { background: transparent; }
.ph-book-list::-webkit-scrollbar-thumb { background: #2a2a38; border-radius: 3px; }
.ph-book-row {
    display: grid;
    grid-template-columns: minmax(108px, 1.2fr) repeat(3, minmax(0, 1fr));
    gap: 6px;
    align-items: center;
    padding: 7px 8px;
    border-radius: 8px;
    border: 1px solid #ffffff0f;
    background: linear-gradient(120deg, #171722 0%, #101017 62%, #0c0c12 100%);
    box-shadow: inset 0 1px 0 #ffffff0a;
    transition: border-color 0.18s ease, box-shadow 0.18s ease;
}
.ph-book-row:hover {
    border-color: #ff900055;
    box-shadow: inset 0 1px 0 #ffffff14, 0 6px 16px #00000055, 0 0 12px #ff90001f;
}
.ph-book-name {
    display: flex;
    align-items: center;
    gap: 8px;
    min-width: 0;
    font-family: var(--ph-sans);
    font-size: 11px;
    font-weight: 700;
    color: var(--ph-text);
}
.ph-book-name > span:last-child {
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
}
.ph-book-badge {
    flex: 0 0 22px;
    width: 22px;
    height: 22px;
    border-radius: 6px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-family: 'DM Mono', monospace;
    font-size: 8px;
    font-weight: 700;
    letter-spacing: 0.01em;
    border: 1px solid;
    box-shadow: inset 0 1px 0 #ffffff12;
}
.ph-book-cell {
    font-family: 'DM Mono', monospace;
    font-size: 9px;
    color: #d8d8e4;
    min-width: 0;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}
.ph-book-pair {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    white-space: nowrap;
}
.ph-book-pair i { font-style: normal; color: var(--ph-dim); }
.ph-book-pair .pos { color: #7ef0a6; }
.ph-book-pair .neg { color: #ff9b9b; }
.ph-book-sub { font-size: 8.5px; color: var(--ph-dim); margin-left: 4px; }
.ph-book-dash { color: var(--ph-dim); }
.ph-book-empty {
    padding: 12px;
    border-radius: 9px;
    border: 1px solid #ffffff0a;
    background: #0d0d14;
    font-family: var(--ph-sans);
    font-size: 11px;
    color: var(--ph-dim);
}

/* Player prop card */
.ph-prop-card {
    position: relative;
    overflow: hidden;
    margin-bottom: 6px;
    padding: 12px 14px;
    border-radius: 14px;
    border: 1px solid #ff900045;
    background:
        radial-gradient(300px 150px at 100% 0%, #ff90001c, transparent 68%),
        radial-gradient(240px 140px at 0% 100%, #38bdf812, transparent 70%),
        linear-gradient(145deg, #1b1b26 0%, #101017 58%, #0c0c12 100%);
    box-shadow: 0 10px 26px #00000055, 0 0 0 1px #ff900014, inset 0 1px 0 #ffffff12;
}
.ph-prop-card::before {
    content: "";
    position: absolute;
    inset: 0;
    border-radius: 14px;
    padding: 1px;
    background: linear-gradient(135deg, #ff900085 0%, #ffffff10 30%, #38bdf866 100%);
    -webkit-mask: linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0);
    -webkit-mask-composite: xor;
    mask: linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0);
    mask-composite: exclude;
    pointer-events: none;
    z-index: 2;
}
.ph-prop-summary {
    position: relative;
    z-index: 1;
    display: grid;
    grid-template-columns: 76px minmax(170px, 1fr) minmax(170px, 1.05fr) 190px;
    grid-template-areas: "avatar ident form line";
    gap: 14px;
    align-items: center;
}
.ph-prop-avatar-cell { grid-area: avatar; }
.ph-prop-ident { grid-area: ident; min-width: 0; }
.ph-prop-form { grid-area: form; min-width: 0; }
.ph-prop-linebox { grid-area: line; }
.ph-prop-avatar {
    position: relative;
    width: 72px;
    height: 72px;
    border-radius: 50%;
    overflow: hidden;
    display: flex;
    align-items: center;
    justify-content: center;
    background: radial-gradient(circle at 50% 35%, #252534 0%, #111119 78%);
    border: 1px solid #ffffff22;
    box-shadow: 0 0 0 2px #38bdf855, 0 0 22px #38bdf844, inset 0 1px 0 #ffffff20;
}
.ph-prop-avatar img {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    object-fit: cover;
}
.ph-prop-initials {
    font-family: 'DM Mono', monospace;
    font-size: 16px;
    color: var(--ph-muted);
}
.ph-prop-name {
    font-family: var(--ph-sans);
    font-size: 22px;
    font-weight: 700;
    letter-spacing: -0.02em;
    line-height: 1.15;
    color: var(--ph-text);
}
.ph-prop-team {
    margin-top: 3px;
    font-family: var(--ph-sans);
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 0.02em;
    color: var(--ph-muted);
}
.ph-prop-team-abbr { color: #38bdf8; font-weight: 700; text-transform: uppercase; }
.ph-prop-team-meta { color: var(--ph-muted); text-transform: uppercase; }
.ph-prop-chips { display: flex; flex-wrap: wrap; gap: 5px; margin-top: 6px; }
.ph-prop-chip {
    display: inline-flex;
    align-items: center;
    font-family: 'DM Mono', monospace;
    font-size: 8.5px;
    font-weight: 600;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    border-radius: 999px;
    padding: 3px 8px;
    white-space: nowrap;
}
.ph-prop-form-title {
    font-family: 'DM Mono', monospace;
    font-size: 8px;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: var(--ph-dim);
    margin-bottom: 5px;
}
.ph-prop-bars {
    display: flex;
    align-items: flex-end;
    gap: 3px;
    height: 44px;
}
.ph-prop-bar-wrap {
    flex: 1;
    min-width: 0;
    height: 100%;
    display: flex;
    align-items: flex-end;
}
.ph-prop-bar {
    width: 100%;
    min-height: 3px;
    border-radius: 3px 3px 1px 1px;
}
.ph-prop-bar.is-over {
    background: linear-gradient(180deg, #ffb84d 0%, #ff9000 58%, #c46a00 100%);
    box-shadow: 0 0 10px #ff900066, inset 0 1px 0 #ffffff66;
}
.ph-prop-bar.is-under {
    background: linear-gradient(180deg, #ff7a7a 0%, #ef4444 58%, #a81f1f 100%);
    box-shadow: 0 0 10px #ef444455, inset 0 1px 0 #ffffff55;
}
.ph-prop-linebox {
    margin-left: auto;
    min-width: 190px;
    padding: 9px 12px;
    border-radius: 10px;
    border: 1px solid #ff900040;
    background: linear-gradient(145deg, #1c1c27 0%, #0f0f16 72%);
    box-shadow: inset 0 1px 0 #ffffff14, 0 0 14px #ff900014;
    text-align: right;
}
.ph-prop-line-label {
    font-family: 'DM Mono', monospace;
    font-size: 8px;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: var(--ph-dim);
}
.ph-prop-line-value {
    font-family: var(--ph-sans);
    font-size: 24px;
    font-weight: 800;
    line-height: 1.1;
    color: var(--ph-text);
}
.ph-prop-bookline {
    font-family: 'DM Mono', monospace;
    font-size: 9px;
    color: var(--ph-muted);
    margin-top: 2px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

/* Prop detail expander */
.stApp [class*="st-key-prop_exp_"] [data-testid="stExpander"] {
    background: linear-gradient(145deg, #1b1b26 0%, #111119 60%, #0c0c12 100%);
    border: 1px solid #ff900040;
    border-radius: 12px;
    overflow: hidden;
    box-shadow: 0 8px 22px #00000055, 0 0 0 1px #ff900014, inset 0 1px 0 #ffffff10;
}
.stApp [class*="st-key-prop_exp_"] [data-testid="stExpander"] summary {
    justify-content: center;
    padding: 9px 14px !important;
    background: radial-gradient(260px 80px at 50% 0%, #ff900018, transparent 70%);
}
.stApp [class*="st-key-prop_exp_"] [data-testid="stExpander"] summary p {
    font-family: var(--ph-sans) !important;
    font-size: 12px !important;
    font-weight: 700 !important;
    letter-spacing: 0.03em !important;
    text-transform: none !important;
    color: var(--ph-text) !important;
}
.stApp [class*="st-key-prop_exp_"] [data-testid="stExpanderDetails"] {
    padding: 0 14px 14px;
}
.stApp [class*="st-key-prop_exp_trend_"] {
    margin-top: 7px;
}
/* Streamlit stacks each st.markdown on a 16px block gap. The card bodies read
   tighter, so scope an 8px rhythm to the popup and the prop-card expander.
   The dialog renders in a body-level portal, outside .stApp. stDialog is an
   internal test id; re-check it when the Streamlit pin moves. */
[data-testid="stDialog"] [data-testid="stVerticalBlock"] { gap: 8px; }
.stApp [class*="st-key-prop_exp_"] [data-testid="stExpanderDetails"] [data-testid="stVerticalBlock"] {
    gap: 8px;
}
/* Streamlit cancels a trailing <p> margin on every markdown block with
   margin-bottom:-16px. The card HTML has no <p>, so that offset turns into a
   16px overlap between boxes. Zero it for our own blocks only. */
[data-testid="stMarkdownContainer"]:has(> .ph-prop-card),
[data-testid="stMarkdownContainer"]:has(> .ph-hero),
[data-testid="stMarkdownContainer"]:has(> .ph-kpis),
[data-testid="stMarkdownContainer"]:has(> .ph-panel),
[data-testid="stMarkdownContainer"]:has(> .ph-group),
[data-testid="stMarkdownContainer"]:has(> .ph-groups),
[data-testid="stMarkdownContainer"]:has(> .ph-form-body),
[data-testid="stMarkdownContainer"]:has(> .ph-prop-chart),
[data-testid="stMarkdownContainer"]:has(> .ph-group-grid),
[data-testid="stMarkdownContainer"]:has(> .ph-prop-markets),
[data-testid="stMarkdownContainer"]:has(> .ph-prop-books-wrap) {
    margin-bottom: 0;
}
/* Streamlit measures each element and can leave the container a few px short
   of its content, which clips the bottom of the card (chart axis labels).
   Let our static card blocks size themselves. */
[data-testid="stElementContainer"]:has(.ph-form-body),
[data-testid="stElementContainer"]:has(.ph-hero),
[data-testid="stElementContainer"]:has(.ph-kpis),
[data-testid="stElementContainer"]:has(.ph-panel),
[data-testid="stElementContainer"]:has(.ph-group),
[data-testid="stElementContainer"]:has(.ph-groups),
[data-testid="stElementContainer"]:has(.ph-prop-card),
[data-testid="stElementContainer"]:has(.ph-prop-markets),
[data-testid="stElementContainer"]:has(.ph-prop-books-wrap) {
    height: auto !important;
    overflow: visible !important;
}
.ph-prop-chart-panel {
    position: relative;
    overflow: hidden;
    margin-top: 4px;
    padding: 12px 14px;
    border-radius: 12px;
    border: 1px solid #ffffff12;
    background:
        radial-gradient(220px 120px at 100% 0%, #ff900014, transparent 70%),
        linear-gradient(145deg, #171722 0%, #0f0f16 65%, #0c0c12 100%);
    box-shadow: inset 0 1px 0 #ffffff0f;
}
.ph-prop-detail-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
}
.ph-prop-detail-title {
    font-family: 'DM Mono', monospace;
    font-size: 9px;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: var(--ph-muted);
}
.ph-prop-avg-pill {
    font-family: 'DM Mono', monospace;
    font-size: 10px;
    color: var(--ph-text);
    background: #0a0a10;
    border: 1px solid #ffffff18;
    border-radius: 999px;
    padding: 4px 10px;
}
.ph-prop-chart { margin-top: 8px; }
.ph-prop-chart-body {
    display: flex;
    align-items: flex-end;
    gap: 4px;
}
.ph-prop-yaxis {
    position: relative;
    flex: 0 0 26px;
    width: 26px;
    align-self: stretch;
}
.ph-prop-ytick {
    position: absolute;
    right: 0;
    transform: translateY(50%);
    font-family: 'DM Mono', monospace;
    font-size: 8.5px;
    line-height: 1;
    color: var(--ph-dim);
}
.ph-prop-plot {
    position: relative;
    flex: 1;
    min-width: 0;
    display: flex;
    align-items: flex-end;
    gap: 3px;
}
.ph-prop-col {
    flex: 1;
    min-width: 0;
    height: 100%;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: flex-end;
}
.ph-prop-col-val {
    font-family: var(--ph-sans);
    font-size: 13px;
    font-weight: 800;
    color: var(--ph-text);
    margin-bottom: 4px;
}
.ph-prop-col-bar { width: 100%; border-radius: 3px 3px 1px 1px; }
.ph-prop-col-bar.is-over {
    background: linear-gradient(180deg, #ffb84d 0%, #ff9000 55%, #c46a00 100%);
    border: 1px solid #ffb34788;
    box-shadow: 0 0 14px #ff900066, inset 0 1px 0 #ffffff66;
}
.ph-prop-col-bar.is-under {
    background: linear-gradient(180deg, #ff7a7a 0%, #ef4444 55%, #a81f1f 100%);
    border: 1px solid #ff8b8b77;
    box-shadow: 0 0 14px #ef444455, inset 0 1px 0 #ffffff55;
}
.ph-prop-line {
    position: absolute;
    left: 0;
    right: 0;
    border-top: 1px dashed #ff900080;
    pointer-events: none;
}
.ph-prop-xaxis { display: flex; gap: 3px; margin-top: 6px; margin-left: 30px; }
.ph-prop-xlabel {
    flex: 1;
    min-width: 0;
    text-align: center;
    font-family: 'DM Mono', monospace;
    font-size: 8px;
    color: var(--ph-dim);
    line-height: 1.35;
}
.ph-prop-metrics {
    display: grid;
    grid-template-columns: repeat(5, minmax(0, 1fr));
    gap: 6px;
    margin-top: 10px;
}
.ph-prop-metric {
    position: relative;
    text-align: center;
    padding: 9px 4px;
    border-radius: 9px;
    border: 1px solid #ffffff12;
    background: linear-gradient(155deg, #1c1c27 0%, #101017 72%);
    box-shadow: inset 0 1px 0 #ffffff12, 0 4px 12px #00000044;
}
.ph-prop-metric-value {
    font-family: var(--ph-sans);
    font-size: 16px;
    font-weight: 800;
    line-height: 1.15;
    color: var(--ph-text);
}
.ph-prop-metric-label {
    font-family: 'DM Mono', monospace;
    font-size: 8px;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: var(--ph-dim);
    margin-top: 3px;
}
.ph-prop-metric-sub {
    font-family: 'DM Mono', monospace;
    font-size: 8px;
    color: var(--ph-dim);
}
.ph-prop-markets {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 6px;
    margin-top: 6px;
}
.ph-prop-market {
    position: relative;
    overflow: hidden;
    padding: 10px 12px;
    border-radius: 10px;
    border: 1px solid #ffffff12;
    background: linear-gradient(145deg, #1a1a24 0%, #0f0f16 68%, #0c0c12 100%);
    box-shadow: inset 0 1px 0 #ffffff0f, 0 4px 12px #00000044;
}
.ph-prop-market-head {
    display: flex;
    align-items: center;
    gap: 7px;
}
.ph-prop-market-icon {
    width: 22px;
    height: 22px;
    border-radius: 6px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: #ff900014;
    border: 1px solid #ff900033;
    color: var(--ph-accent);
    flex-shrink: 0;
}
.ph-prop-market-icon svg { width: 13px; height: 13px; }
.ph-prop-market-name {
    font-family: var(--ph-sans);
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.04em;
    text-transform: uppercase;
    color: var(--ph-text);
}
.ph-prop-market-head .ph-prop-chip { margin-left: auto; }
.ph-prop-market-empty {
    font-family: var(--ph-sans);
    font-size: 11px;
    color: var(--ph-dim);
    margin-top: 7px;
}
.ph-prop-market-age {
    font-family: 'DM Mono', monospace;
    font-size: 9.5px;
    letter-spacing: 0.03em;
}
.ph-prop-market-lines { margin-top: 8px; }
.ph-prop-market-row {
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    gap: 8px;
}
.ph-prop-market-side {
    font-family: 'DM Mono', monospace;
    font-size: 10px;
    letter-spacing: 0.02em;
    color: var(--ph-muted);
}
.ph-prop-market-pct {
    font-family: 'DM Mono', monospace;
    font-size: 14px;
    font-weight: 600;
    line-height: 1;
    color: var(--ph-text);
}
.ph-prop-meter {
    height: 5px;
    border-radius: 999px;
    background: #0a0a10;
    border: 1px solid #ffffff0a;
    overflow: hidden;
    margin: 6px 0;
}
.ph-prop-meter-fill { height: 100%; border-radius: 999px; }
.ph-prop-market-note {
    font-family: 'DM Mono', monospace;
    font-size: 9.5px;
    color: var(--ph-dim);
    margin-top: 2px;
}
.ph-prop-prob {
    display: flex;
    justify-content: space-between;
    margin-top: 7px;
    font-family: 'DM Mono', monospace;
    font-size: 9px;
    color: var(--ph-muted);
}
.ph-prop-market-edge {
    font-family: 'DM Mono', monospace;
    font-size: 9px;
    color: var(--ph-muted);
    margin-top: 5px;
}
.ph-prop-books-wrap { margin-top: 8px; }
.ph-prop-books-title {
    font-family: 'DM Mono', monospace;
    font-size: 9px;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: var(--ph-dim);
    margin-bottom: 6px;
}
.ph-prop-books {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(145px, 1fr));
    gap: 5px;
}
.ph-prop-book {
    padding: 8px 10px;
    border-radius: 9px;
    border: 1px solid #ffffff12;
    background: linear-gradient(145deg, #1a1a24 0%, #0f0f16 72%);
    box-shadow: inset 0 1px 0 #ffffff0f;
    transition: border-color 0.18s ease, box-shadow 0.18s ease;
}
.ph-prop-book:hover {
    border-color: #ff900055;
    box-shadow: inset 0 1px 0 #ffffff14, 0 6px 16px #00000055, 0 0 12px #ff90001f;
}
.ph-prop-book-head {
    display: flex;
    align-items: center;
    gap: 7px;
    margin-bottom: 6px;
}
.ph-prop-book-badge {
    flex: 0 0 20px;
    width: 20px;
    height: 20px;
    border-radius: 5px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-family: 'DM Mono', monospace;
    font-size: 7.5px;
    font-weight: 700;
    border: 1px solid;
    box-shadow: inset 0 1px 0 #ffffff12;
}
.ph-prop-book-name {
    font-family: var(--ph-sans);
    font-size: 11px;
    font-weight: 700;
    color: var(--ph-text);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}
.ph-prop-book-line {
    display: flex;
    align-items: center;
    gap: 5px;
    font-family: 'DM Mono', monospace;
    font-size: 9px;
    color: #d8d8e4;
    margin-top: 2px;
}
.ph-prop-book-line i { font-style: normal; color: var(--ph-dim); }
.ph-prop-book-line .o { color: #7ef0a6; min-width: 30px; }
.ph-prop-book-line .u { color: #ff9b9b; min-width: 30px; }
.ph-prop-books-empty {
    margin-top: 10px;
    font-family: var(--ph-sans);
    font-size: 11px;
    color: var(--ph-dim);
}

/* Player card: explicit line, grouped readouts */
.ph-line-card {
    display: inline-block;
    max-width: 100%;
    padding: 8px 11px;
    border-radius: 10px;
    border: 1px solid #ff900040;
    background: linear-gradient(145deg, #1c1c27 0%, #0f0f16 72%);
    box-shadow: inset 0 1px 0 #ffffff14, 0 0 14px #ff900014;
    text-align: right;
}
.ph-line-card-label {
    font-family: 'DM Mono', monospace;
    font-size: 8px;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: var(--ph-dim);
}
.ph-line-card-value {
    font-family: var(--ph-sans);
    font-size: 24px;
    font-weight: 800;
    line-height: 1.1;
    color: var(--ph-text);
}
.ph-line-card-sides {
    display: flex;
    flex-direction: column;
    gap: 2px;
    margin-top: 5px;
    padding-top: 5px;
    border-top: 1px solid #ffffff12;
}
.ph-line-card-row {
    display: flex;
    align-items: baseline;
    justify-content: flex-end;
    gap: 5px;
    font-family: 'DM Mono', monospace;
    font-size: 9.5px;
    white-space: nowrap;
}
.ph-line-card-side { font-weight: 600; }
.ph-line-card-side.is-over { color: #7ef0a6; }
.ph-line-card-side.is-under { color: #ff9b9b; }
.ph-line-card-price { color: var(--ph-text); }
.ph-line-card-book {
    color: var(--ph-muted);
    max-width: 110px;
    overflow: hidden;
    text-overflow: ellipsis;
}

.ph-groups {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
    gap: 6px;
    margin-top: 0;
    align-items: start;
}
.ph-group {
    padding: 9px 11px 10px;
    border-radius: 11px;
    border: 1px solid #ffffff12;
    background: linear-gradient(150deg, #16161f 0%, #101017 72%, #0c0c12 100%);
    box-shadow: inset 0 1px 0 #ffffff0d;
}
.ph-group--tile {
    display: grid;
    grid-template-columns: minmax(0, 1fr) auto;
    gap: 12px;
    align-items: center;
}
.ph-group-main { min-width: 0; }
.ph-group--wide { grid-column: 1 / -1; }
.ph-group-head {
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    gap: 8px;
    margin-bottom: 6px;
}
.ph-group-title {
    font-family: 'DM Mono', monospace;
    font-size: 9px;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: var(--ph-muted);
}
.ph-group-meta {
    font-family: 'DM Mono', monospace;
    font-size: 9px;
    color: var(--ph-dim);
    white-space: nowrap;
}
.ph-group-grid {
    display: grid;
    gap: 6px 8px;
    align-items: start;
}
.ph-group-grid--chart {
    margin-top: 10px;
    grid-template-columns: repeat(auto-fit, minmax(96px, 1fr));
}
.ph-group-note {
    margin-top: 6px;
    font-family: 'DM Mono', monospace;
    font-size: 8.5px;
    line-height: 1.4;
    color: var(--ph-dim);
}
.ph-group .ph-prop-chart { margin-top: 0; }
.ph-readout { min-width: 0; }
.ph-readout-label {
    font-family: 'DM Mono', monospace;
    font-size: 8px;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    line-height: 1.25;
    color: var(--ph-dim);
}
.ph-readout-value {
    margin-top: 1px;
    font-family: var(--ph-sans);
    font-size: 17px;
    font-weight: 800;
    line-height: 1.2;
    letter-spacing: -0.01em;
    color: var(--ph-text);
}
.ph-readout-sub {
    margin-top: 0;
    font-family: 'DM Mono', monospace;
    font-size: 8.5px;
    line-height: 1.4;
    color: var(--ph-dim);
}

.ph-grade-tile {
    width: 86px;
    padding: 9px 6px 8px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 2px;
    border-radius: 12px;
    border: 1px solid #ffffff16;
    background:
        radial-gradient(60px 50px at 50% 12%, #ffffff0d, transparent 72%),
        linear-gradient(160deg, #1c1c27 0%, #0d0d14 78%);
    box-shadow: inset 0 1px 0 #ffffff12, 0 4px 12px #00000044;
}
.ph-grade-ring { position: relative; width: 46px; height: 46px; }
.ph-grade-ring svg { width: 46px; height: 46px; display: block; }
.ph-grade-letter {
    position: absolute;
    inset: 0;
    display: flex;
    align-items: center;
    justify-content: center;
    font-family: var(--ph-sans);
    font-size: 15px;
    font-weight: 800;
    letter-spacing: -0.02em;
}
.ph-grade-caption {
    margin-top: 3px;
    font-family: 'DM Mono', monospace;
    font-size: 7.5px;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: var(--ph-dim);
}
.ph-grade-sub {
    font-family: 'DM Mono', monospace;
    font-size: 8.5px;
    color: var(--ph-muted);
}

/* Player card popup: hero band, KPI strip, panels */
.ph-hero {
    position: relative;
    overflow: hidden;
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 16px;
    padding: 16px 18px;
    border-radius: 16px;
    border: 1px solid color-mix(in srgb, var(--team, #ff9000) 48%, #ffffff1f);
    background:
        radial-gradient(380px 170px at 6% 8%, color-mix(in srgb, var(--team, #ff9000) 26%, transparent), transparent 72%),
        radial-gradient(320px 180px at 100% 0%, #ff90001f, transparent 70%),
        linear-gradient(135deg, #1a1a26 0%, #101018 62%, #0b0b11 100%);
    box-shadow: 0 14px 34px #00000066, inset 0 1px 0 #ffffff14;
}
.ph-hero-watermark {
    position: absolute;
    left: 46%;
    top: 50%;
    width: 150px;
    height: 150px;
    object-fit: contain;
    transform: translateY(-50%) rotate(-8deg);
    opacity: 0.07;
    pointer-events: none;
}
.ph-hero-photo {
    position: relative;
    z-index: 1;
    flex: 0 0 auto;
    width: 86px;
    height: 86px;
    border-radius: 50%;
    overflow: hidden;
    display: flex;
    align-items: center;
    justify-content: center;
    background: radial-gradient(circle at 50% 30%, #262634 0%, #101018 80%);
    border: 1px solid color-mix(in srgb, var(--team, #ff9000) 70%, #ffffff33);
    box-shadow:
        0 0 0 3px color-mix(in srgb, var(--team, #ff9000) 28%, transparent),
        0 0 26px color-mix(in srgb, var(--team, #ff9000) 45%, transparent);
}
.ph-hero-photo img {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    object-fit: cover;
}
.ph-hero-initials {
    font-family: 'DM Mono', monospace;
    font-size: 20px;
    color: var(--ph-muted);
}
.ph-hero-id { position: relative; z-index: 1; flex: 1 1 240px; min-width: 0; }
.ph-hero-name {
    font-family: var(--ph-sans);
    font-size: 28px;
    font-weight: 800;
    letter-spacing: -0.025em;
    line-height: 1.1;
    color: var(--ph-text);
}
.ph-hero-meta {
    margin-top: 4px;
    font-family: 'DM Mono', monospace;
    font-size: 11px;
    letter-spacing: 0.09em;
    text-transform: uppercase;
    color: var(--ph-muted);
}
.ph-hero-when {
    display: flex;
    align-items: center;
    gap: 6px;
    margin-top: 7px;
    font-family: 'DM Mono', monospace;
    font-size: 11px;
    color: var(--ph-accent);
}
.ph-hero-when svg { width: 14px; height: 14px; flex: 0 0 14px; }
.ph-hero-line { position: relative; z-index: 1; margin-left: auto; }
.ph-hero .ph-line-card {
    min-width: 214px;
    padding: 10px 13px;
    border-color: color-mix(in srgb, var(--team, #ff9000) 45%, #ffffff24);
    background: linear-gradient(150deg, #20202c 0%, #101018 72%);
    box-shadow: inset 0 1px 0 #ffffff1a, 0 8px 20px #00000055;
}
.ph-hero .ph-line-card-value { font-size: 30px; }

.ph-kpis {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(128px, 1fr));
    gap: 8px;
}
.ph-kpi {
    padding: 10px 12px;
    border-radius: 12px;
    border: 1px solid #ffffff12;
    background: linear-gradient(150deg, #1a1a25 0%, #101017 72%);
    box-shadow: inset 0 1px 0 #ffffff10;
}
.ph-kpi-head { display: flex; align-items: center; gap: 6px; }
.ph-kpi-icon { display: flex; width: 15px; height: 15px; flex: 0 0 15px; }
.ph-kpi-icon svg { width: 15px; height: 15px; }
.ph-kpi-label {
    font-family: 'DM Mono', monospace;
    font-size: 8px;
    letter-spacing: 0.07em;
    text-transform: uppercase;
    color: var(--ph-muted);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}
.ph-kpi-value {
    margin-top: 5px;
    font-family: var(--ph-sans);
    font-size: 24px;
    font-weight: 800;
    letter-spacing: -0.02em;
    line-height: 1.05;
    color: var(--ph-text);
}
.ph-kpi-sub {
    margin-top: 2px;
    font-family: 'DM Mono', monospace;
    font-size: 8.5px;
    color: var(--ph-dim);
}

.ph-panel {
    padding: 12px 14px;
    border-radius: 13px;
    border: 1px solid #ffffff12;
    background: linear-gradient(155deg, #171722 0%, #0e0e15 72%);
    box-shadow: inset 0 1px 0 #ffffff0f;
}
.ph-panel-head {
    display: flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 8px;
}
.ph-panel-icon { display: flex; width: 16px; height: 16px; color: var(--ph-accent); }
.ph-panel-icon svg { width: 16px; height: 16px; }
.ph-panel-title {
    font-family: var(--ph-sans);
    font-size: 14px;
    font-weight: 800;
    letter-spacing: -0.01em;
    color: var(--ph-text);
}
.ph-panel-meta {
    margin-left: auto;
    font-family: 'DM Mono', monospace;
    font-size: 8.5px;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: var(--ph-dim);
}
.ph-panel-note {
    font-family: var(--ph-sans);
    font-size: 11px;
    color: var(--ph-dim);
}
.ph-panel-head-text {
    display: flex;
    flex-direction: column;
    gap: 1px;
    min-width: 0;
}
.ph-panel-sub {
    font-family: 'DM Mono', monospace;
    font-size: 8.5px;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    color: var(--ph-dim);
}
.ph-panel-foot {
    margin-top: 8px;
    padding-top: 8px;
    border-top: 1px solid #ffffff0f;
    font-family: 'DM Mono', monospace;
    font-size: 8px;
    line-height: 1.5;
    color: var(--ph-dim);
}

/* Splits: one row per situation with over/under counts */
.ph-split-list {
    display: flex;
    flex-direction: column;
    gap: 4px;
}
.ph-split-row {
    display: flex;
    align-items: center;
    gap: 9px;
    padding: 6px 9px;
    border-radius: 9px;
    border: 1px solid #ffffff0d;
    background: #ffffff05;
}
.ph-split-icon {
    display: flex;
    width: 15px;
    height: 15px;
    flex: 0 0 15px;
    color: var(--ph-info);
}
.ph-split-icon svg { width: 15px; height: 15px; }
.ph-split-body { flex: 1; min-width: 0; }
.ph-split-label {
    font-family: var(--ph-sans);
    font-size: 12px;
    font-weight: 700;
    color: var(--ph-text);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}
.ph-split-sub {
    margin-top: 1px;
    font-family: 'DM Mono', monospace;
    font-size: 8.5px;
    color: var(--ph-dim);
}
.ph-split-pills {
    display: flex;
    gap: 4px;
    flex: 0 0 auto;
}
.ph-split-pill {
    display: inline-flex;
    align-items: baseline;
    gap: 3px;
    padding: 3px 7px;
    border-radius: 7px;
    font-family: 'DM Mono', monospace;
    font-size: 10px;
    font-weight: 600;
    line-height: 1.3;
}
.ph-split-pill b { font-size: 8px; font-weight: 700; opacity: 0.85; }
.ph-split-pill.is-over {
    color: #7ef0a6;
    background: #22c55e14;
    border: 1px solid #22c55e4d;
}
.ph-split-pill.is-under {
    color: #ff9b9b;
    background: #ef444414;
    border: 1px solid #ef44444d;
}

/* With / without teammates: 2x2 cards */
.ph-mate-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 6px;
}
.ph-mate {
    padding: 9px 11px;
    border-radius: 10px;
    border: 1px solid #ffffff12;
    background: linear-gradient(150deg, #1b1b26 0%, #111119 75%);
    box-shadow: inset 0 1px 0 #ffffff0c;
}
.ph-mate-label {
    font-family: 'DM Mono', monospace;
    font-size: 8px;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    color: var(--ph-muted);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}
.ph-mate-value {
    margin-top: 3px;
    font-family: var(--ph-sans);
    font-size: 25px;
    font-weight: 800;
    line-height: 1.05;
    color: var(--ph-text);
}
.ph-mate-value.is-over { color: #7ef0a6; }
.ph-mate-value.is-under { color: #ff9b9b; }
.ph-mate-sub {
    margin-top: 2px;
    font-family: 'DM Mono', monospace;
    font-size: 8.5px;
    color: var(--ph-dim);
}

/* Streamlit container used as the recent-form panel */
[class*="st-key-pcpanel_form_"] {
    padding: 12px 14px;
    border-radius: 13px;
    border: 1px solid #ffffff12;
    background: linear-gradient(155deg, #171722 0%, #0e0e15 72%);
    box-shadow: inset 0 1px 0 #ffffff0f;
    gap: 6px;
}
[class*="st-key-pcpanel_form_"] .ph-panel-head { margin-bottom: 0; }

.ph-mini-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 6px;
}
.ph-mini {
    padding: 8px 10px;
    border-radius: 10px;
    border: 1px solid #ffffff10;
    background: linear-gradient(150deg, #1c1c27 0%, #111119 72%);
    box-shadow: inset 0 1px 0 #ffffff0c;
}
.ph-mini--current {
    border-color: #ff900050;
    background: linear-gradient(150deg, #231d16 0%, #131009 78%);
}
.ph-mini-label {
    font-family: 'DM Mono', monospace;
    font-size: 8px;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: var(--ph-muted);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}
.ph-mini-value {
    margin-top: 3px;
    font-family: var(--ph-sans);
    font-size: 19px;
    font-weight: 800;
    line-height: 1.1;
    color: var(--ph-text);
}
.ph-mini-sub {
    margin-top: 1px;
    font-family: 'DM Mono', monospace;
    font-size: 8.5px;
    color: var(--ph-dim);
}

.ph-vs-wrap { display: flex; align-items: center; gap: 10px; }
.ph-vs {
    flex: 1;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
}
.ph-vs-team {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 5px;
    min-width: 0;
}
.ph-vs-logo { width: 46px; height: 46px; object-fit: contain; }
.ph-vs-logo--empty { display: block; }
.ph-vs-abbr {
    font-family: var(--ph-sans);
    font-size: 13px;
    font-weight: 800;
    letter-spacing: 0.02em;
    color: var(--ph-text);
}
.ph-vs-badge {
    width: 30px;
    height: 30px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-family: 'DM Mono', monospace;
    font-size: 8.5px;
    letter-spacing: 0.04em;
    color: var(--ph-muted);
    border: 1px solid #ffffff1c;
    background: #0c0c12;
    flex: 0 0 30px;
}
.ph-vs-line {
    display: flex;
    justify-content: space-between;
    gap: 8px;
    margin-top: 10px;
    padding-top: 8px;
    border-top: 1px solid #ffffff0f;
    font-family: 'DM Mono', monospace;
    font-size: 9.5px;
    color: var(--ph-text);
}

.ph-insight {
    display: flex;
    align-items: flex-start;
    gap: 10px;
}
.ph-insight-icon { display: flex; width: 17px; height: 17px; color: var(--ph-accent); flex: 0 0 17px; }
.ph-insight-icon svg { width: 17px; height: 17px; }
.ph-insight-body { min-width: 0; flex: 1; }
.ph-insight-text {
    margin-top: 4px;
    font-family: var(--ph-sans);
    font-size: 12px;
    line-height: 1.55;
    color: #d8d8e4;
}
.ph-insight-pill {
    flex: 0 0 auto;
    align-self: center;
    font-family: 'DM Mono', monospace;
    font-size: 9px;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    border-radius: 999px;
    padding: 5px 11px;
    white-space: nowrap;
}

/* Trends category dropdowns */
.stApp [class*="st-key-trend_sec_"] [data-testid="stExpander"] {
    background: linear-gradient(145deg, #1a1a24 0%, #111119 60%, #0c0c12 100%);
    border: 1px solid #ffffff12;
    border-radius: 12px;
    margin-bottom: 10px;
    overflow: hidden;
    box-shadow: inset 0 1px 0 #ffffff10, 0 6px 18px #00000044;
    transition: border-color 0.18s ease, box-shadow 0.18s ease;
}
.stApp [class*="st-key-trend_sec_"] [data-testid="stExpander"]:hover {
    border-color: #ff900055;
    box-shadow: inset 0 1px 0 #ffffff14, 0 8px 22px #00000055, 0 0 14px #ff90001f;
}
.stApp [class*="st-key-trend_sec_"] [data-testid="stExpander"] summary {
    padding: 12px 14px !important;
}
.stApp [class*="st-key-trend_sec_"] [data-testid="stExpander"] summary p {
    font-family: var(--ph-sans) !important;
    font-size: 13px !important;
    font-weight: 700 !important;
    letter-spacing: 0.03em !important;
    text-transform: uppercase !important;
    color: var(--ph-text) !important;
}
.stApp [class*="st-key-trend_sec_"] [data-testid="stExpander"] summary svg {
    color: var(--ph-accent) !important;
}
.stApp [class*="st-key-trend_sec_"] [data-testid="stExpanderDetails"] {
    padding: 0 12px 12px;
}
.stApp [class*="st-key-prop_exp_trend_"] [data-testid="stExpander"] summary p {
    text-transform: none !important;
}
.stApp [class*="st-key-prop_exp_trend_"] [data-testid="stExpanderDetails"] {
    padding: 0 14px 14px;
}

/* News feed */
.pe-feed-header {
    display: flex; align-items: center; justify-content: space-between;
    gap: 12px;
    padding: 10px 0 16px; border-bottom: 1px solid #ffffff0f; margin-bottom: 16px;
}
.pe-feed-title {
    font-family: 'Syne', sans-serif; font-size: 16px; font-weight: 800;
    color: #f0f0f5; letter-spacing: 0.01em;
    display: flex; align-items: center; gap: 10px;
}
.pe-live-dot {
    display: inline-block;
    width: 7px; height: 7px; border-radius: 50%; background: #ff9000;
    box-shadow: 0 0 8px #ff900088;
    animation: livepulse 2s infinite;
}
@keyframes livepulse { 0%,100%{opacity:1} 50%{opacity:0.25} }
.pe-feed-meta {
    font-family: 'DM Mono', monospace; font-size: 10px; color: #56566a;
    letter-spacing: 0.1em; text-transform: uppercase;
    white-space: nowrap;
}

/* ---- Shared component classes (cards, nav, panels) ---- */
.pe-card {
    background: var(--ph-surface);
    border: 1px solid var(--ph-border);
    border-radius: 12px;
    padding: 13px 14px;
    min-width: 0;
}
.pe-card:hover { border-color: var(--ph-border-strong); }

/* Prop-card summary: identity | centered recent-form graph | line */
.pe-summary {
    display: grid;
    grid-template-columns: auto auto minmax(0, 1fr) auto;
    grid-template-areas: "avatar name graph line";
    align-items: center;
    gap: 12px;
}
.pe-summary-avatar { grid-area: avatar; }
.pe-summary-name { grid-area: name; min-width: 0; }
.pe-summary-graph {
    grid-area: graph;
    justify-self: center;
    width: 100%;
    max-width: 320px;
}
.pe-summary-line {
    grid-area: line;
    justify-self: end;
    text-align: right;
}
.pe-summary-chips {
    display: flex;
    align-items: center;
    gap: 8px;
    margin-top: 9px;
    flex-wrap: wrap;
}

.pe-chip {
    display: inline-flex; align-items: center; gap: 3px;
    font-family: 'DM Mono', monospace; font-size: 9px;
    letter-spacing: 0.06em; text-transform: uppercase;
    border-radius: 3px; padding: 1px 6px; white-space: nowrap;
}
.pe-line-note {
    font-family: 'DM Mono', monospace; font-size: 9px; color: var(--ph-muted);
}

.pe-panel {
    background: var(--ph-panel);
    border: 1px solid var(--ph-border);
    border-radius: 6px;
    padding: 9px 10px;
    min-width: 0;
}
.pe-panel-title {
    font-family: 'DM Mono', monospace; font-size: 9px; color: var(--ph-dim);
    letter-spacing: 0.08em; text-transform: uppercase;
}

.pe-metric {
    text-align: center; padding: 7px 4px;
    background: var(--ph-panel);
    border: 1px solid #ffffff06; border-radius: 5px; min-width: 0;
}
.pe-metric-value {
    font-family: 'DM Mono', monospace; font-size: 13px; font-weight: 700;
    color: var(--ph-text); line-height: 1.15;
}
.pe-metric-label {
    font-family: 'DM Mono', monospace; font-size: 8px; color: var(--ph-dim);
    letter-spacing: 0.06em; text-transform: uppercase; margin-top: 2px;
}
.pe-metric-sub {
    font-family: 'DM Mono', monospace; font-size: 8px; color: var(--ph-dim);
}

.pe-metric-grid {
    display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 5px;
    margin-top: 10px;
}
.pe-panel-grid {
    display: grid;
    grid-template-columns: minmax(0, 1.35fr) minmax(0, 1fr) minmax(0, 1fr);
    gap: 10px; margin-top: 10px;
}
.pe-panel-grid-2 {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 10px; margin-top: 10px;
}
.pe-books-grid {
    display: flex;
    flex-wrap: wrap;
    align-items: flex-start;
    gap: 5px;
}
.pe-books-grid > div {
    flex: 0 0 auto;
    max-width: 100%;
}

.pe-game-header {
    display: flex; align-items: flex-start; justify-content: space-between;
    gap: 16px;
}

.pe-nav-active {
    font-family: 'DM Mono', monospace; font-size: 10px; font-weight: 500;
    letter-spacing: 0.12em; text-transform: uppercase;
    background: var(--ph-accent); color: var(--ph-bg);
    border-radius: 5px; padding: 9px 12px;
    text-align: center; display: block; white-space: nowrap;
}

/* ---- Responsive breakpoints ---- */
@media (max-width: 760px) {
    div[data-testid="stButton"] > button,
    div[data-testid="stDownloadButton"] > button {
        padding: 11px 12px !important;
        font-size: 11px !important;
    }
    .pe-chip { font-size: 10px; padding: 2px 7px; }
    .pe-metric-value { font-size: 14px; }
    .pe-metric-label, .pe-metric-sub { font-size: 9px; }
    .pe-panel-title { font-size: 10px; }
    .pe-metric-grid { grid-template-columns: repeat(3, minmax(0, 1fr)); }
    .pe-summary {
        grid-template-columns: auto minmax(0, 1.6fr) minmax(0, 1fr);
        grid-template-areas:
            "avatar name name"
            "graph graph line";
        row-gap: 10px;
    }
    .pe-summary-graph { justify-self: stretch; max-width: none; }
    .pe-summary-line { align-self: end; }
}

@media (max-width: 520px) {
    .block-container { padding-top: 1rem; padding-bottom: 2rem; }
    .pe-header { flex-direction: column; align-items: flex-start; gap: 8px; }
    .pe-game-header { flex-direction: column; }
    .pe-panel-grid, .pe-panel-grid-2 { grid-template-columns: 1fr; }
    .pe-subtitle {
        font-size: 8px; letter-spacing: 0.1em; white-space: nowrap;
    }
    .pe-no-mobile { display: none !important; }
    .ph-team-name { font-size: 16px; }
    .ph-side { font-size: 8px; padding: 4px 7px; letter-spacing: 0.08em; }
    .ph-meta-item { font-size: 8px; letter-spacing: 0.08em; }
}

@media (max-width: 980px) {
    .ph-prop-summary {
        grid-template-columns: 66px minmax(0, 1fr) 180px;
        grid-template-areas:
            "avatar ident line"
            "form form form";
        row-gap: 12px;
    }
    .ph-prop-avatar { width: 64px; height: 64px; }
    .ph-prop-name { font-size: 20px; }
}
@media (max-width: 980px) {
    .ph-kpis { grid-template-columns: repeat(3, minmax(0, 1fr)); }
    .ph-hero-watermark { left: auto; right: 30%; opacity: 0.06; }
}
@media (max-width: 700px) {
    .ph-groups { grid-template-columns: 1fr; }
    .ph-mate-grid { grid-template-columns: 1fr; }
    .ph-split-pill { padding: 3px 6px; font-size: 9.5px; }
    .ph-insight { flex-wrap: wrap; }
    .ph-insight-pill { margin-left: 27px; }
    .ph-hero-name { font-size: 20px; }
    .ph-kpi-value { font-size: 21px; }
}
@media (max-width: 860px) {
    .ph-kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    .ph-hero { gap: 10px 12px; padding: 13px 14px; }
    .ph-hero-photo { width: 64px; height: 64px; }
    .ph-hero-id { flex: 1 1 120px; }
    .ph-hero-name { font-size: 22px; }
    .ph-hero-line { width: 100%; margin-left: 0; }
    .ph-hero .ph-line-card { display: block; min-width: 0; text-align: left; }
    .ph-hero .ph-line-card-sides { align-items: flex-start; }
    .ph-hero .ph-line-card-row { justify-content: flex-start; }
}
@media (max-width: 760px) {
    .st-key-game_odds_poly [data-testid="stHorizontalBlock"] {
        flex-direction: column;
    }
    .ph-card-meta { padding: 9px 14px 3px; }
    .ph-team { padding: 7px 14px; gap: 11px; }
    .ph-team-logo { flex-basis: 42px; width: 42px; height: 42px; }
    .ph-team-logo img { width: 32px; height: 32px; }
    .ph-team-name { font-size: 16px; }
    .ph-team-divider { margin: 0 14px; }
    .ph-market { margin: 6px 14px 0; }
    .ph-market-cell { padding: 0 10px; }
    .ph-market-value { font-size: 13px; }
    .stApp [class*="st-key-gamefooter_"] { padding: 7px 14px 8px !important; }
    .stApp [class*="st-key-gamefooter_"] [data-testid="stButton"] button {
        height: 30px !important;
        min-height: 30px !important;
        padding: 0 12px !important;
        font-size: 10px !important;
    }
    .ph-card-watermark { width: 166px; height: 166px; right: -26px; }
    .stApp .ph-trend-card { padding: 11px 14px 12px; gap: 13px; }
    .ph-trend-avatar { flex-basis: 56px; width: 56px; height: 56px; }
    .ph-trend-name { font-size: 17px; }
    .ph-trend-metric { padding: 0 9px; }
    .ph-trend-metric-value { font-size: 13px; }
    .ph-stat-row {
        grid-template-columns: 50px minmax(0, 1fr) 82px minmax(0, 1fr) 50px;
        gap: 8px;
    }
    .ph-stat-val { font-size: 11px; }
    .ph-stat-label { min-width: 76px; padding: 4px 9px; }
    .ph-form-grid { gap: 7px; padding: 11px 14px; }
    .ph-form-tile { padding: 8px 10px; gap: 9px; }
    .ph-form-record { font-size: 17px; }
    .ph-form-pf { font-size: 15px; }
    .ph-h2h { padding: 13px 14px 2px; }
    .ph-lean-card { margin: 10px 14px 11px; padding: 7px 12px; }
    .ph-lean-row { grid-template-columns: minmax(100px, 150px) 1px minmax(0, 1fr); gap: 11px; }
    .ph-odds-card { padding: 14px; }
    .ph-odds-title { font-size: 17px; }
    .stApp [class*="st-key-pred_markets_panel"] { padding: 14px; }
    .ph-book-head, .ph-book-row {
        grid-template-columns: minmax(96px, 1.15fr) repeat(3, minmax(0, 1fr));
        gap: 5px;
    }
    .ph-book-cell { font-size: 8.5px; }
    .ph-book-badge { flex-basis: 20px; width: 20px; height: 20px; font-size: 7.5px; }
    .ph-prop-card { padding: 12px 14px; }
    .ph-prop-summary { grid-template-columns: 60px minmax(0, 1fr) 160px; gap: 14px; }
    .ph-prop-avatar { width: 58px; height: 58px; }
    .ph-prop-name { font-size: 19px; }
    .ph-prop-bars { height: 38px; }
    .ph-prop-linebox { min-width: 160px; padding: 8px 10px; }
    .ph-line-card { padding: 8px 10px; }
    .ph-prop-metrics { grid-template-columns: repeat(3, minmax(0, 1fr)); }
    .ph-prop-books { grid-template-columns: repeat(auto-fill, minmax(135px, 1fr)); }
}

@media (max-width: 520px) {
    .stApp .ph-trend-card { padding: 10px 12px 11px; gap: 11px; }
    .ph-trend-avatar { flex-basis: 48px; width: 48px; height: 48px; }
    .ph-trend-name { font-size: 16px; }
    .ph-trend-head { flex-wrap: wrap; gap: 6px; }
    .ph-trend-metric { padding: 0 7px; }
    .ph-trend-metric-label { font-size: 9px; }
    .ph-trend-metric-value { font-size: 12px; }
    .ph-stat-row {
        grid-template-columns: 42px minmax(0, 1fr) 70px minmax(0, 1fr) 42px;
        gap: 6px;
    }
    .ph-stat-val { font-size: 10px; }
    .ph-stat-label { min-width: 64px; padding: 4px 7px; font-size: 8px; }
    .ph-stat-legend-line { width: min(40px, 9vw); }
    .ph-form-grid { grid-template-columns: 1fr; padding: 10px 12px; }
    .ph-form-record { font-size: 18px; }
    .ph-h2h { padding: 12px 12px 2px; }
    .ph-h2h-date { min-width: 0; font-size: 8px; }
    .ph-h2h-note { display: none; }
    .ph-h2h-match { font-size: 10px; }
    .ph-lean-card { margin: 10px 12px 11px; }
    .ph-lean-row {
        grid-template-columns: 1fr;
        gap: 6px;
        align-items: start;
        padding: 8px 0;
    }
    .ph-lean-divider { display: none; }
    .ph-note { margin: 0 12px 11px; }
    .ph-odds-card { padding: 13px; }
    .ph-odds-grid { grid-template-columns: 1fr; }
    .ph-odds-title { font-size: 16px; }
    .stApp [class*="st-key-pred_markets_panel"] { padding: 13px; }
    .ph-odds-books { font-size: 8px; padding: 4px 8px; }
    .ph-total-fair { margin-left: 0; }
    .ph-book-head-cell svg { display: none; }
    .ph-book-head, .ph-book-row {
        grid-template-columns: minmax(84px, 1.1fr) repeat(3, minmax(0, 1fr));
        gap: 4px;
    }
    .ph-book-cell { font-size: 8px; }
    .ph-book-name { font-size: 10px; gap: 6px; }
    .ph-book-badge { flex-basis: 18px; width: 18px; height: 18px; font-size: 7px; }
    .ph-book-sub { display: none; }
    .ph-prop-card { padding: 11px 12px; }
    .ph-prop-summary {
        grid-template-columns: 56px minmax(0, 1fr);
        grid-template-areas:
            "avatar ident"
            "form form"
            "line line";
        gap: 12px;
    }
    .ph-prop-avatar { width: 52px; height: 52px; }
    .ph-prop-name { font-size: 18px; }
    .ph-prop-linebox { width: 100%; min-width: 0; text-align: left; }
    .ph-line-card { display: block; text-align: left; }
    .ph-line-card-row { justify-content: flex-start; }
    .ph-groups { grid-template-columns: 1fr; }
    .ph-readout-value { font-size: 16px; }
    .ph-grade-tile { width: 78px; }
    .ph-group-grid--chart { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    .ph-prop-metrics { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    .ph-prop-markets { grid-template-columns: 1fr; }
    .ph-prop-books { grid-template-columns: 1fr 1fr; }
    .stApp [class*="st-key-prop_exp_"] [data-testid="stExpanderDetails"] { padding: 0 10px 10px; }
}
</style>
"""


@lru_cache(maxsize=1)
def logo_data_uri() -> str:
    try:
        data = base64.b64encode(LOGO_PATH.read_bytes()).decode("ascii")
    except OSError:
        return ""
    return f"data:image/png;base64,{data}"


def logo_mark(height: int = 38) -> str:
    uri = logo_data_uri()
    if not uri:
        return '<span class="ph-logo-fallback">PropHub</span>'
    return (
        f'<img src="{uri}" alt="PropHub" '
        f'style="height:{height}px;width:auto;display:block;" />'
    )


@lru_cache(maxsize=None)
def asset_uri(name: str, color: str | None = None) -> str:
    """Return a data URI for an asset; SVGs are optionally tinted with ``color``."""
    path = ASSETS_DIR / name
    try:
        if path.suffix.lower() == ".svg":
            text = path.read_text(encoding="utf-8")
            head = text.split(">", 1)[0]
            if color and "fill=" not in head:
                text = text.replace("<svg ", f'<svg fill="{color}" ', 1)
            data = text.encode("utf-8")
            mime = "image/svg+xml"
        else:
            data = path.read_bytes()
            mime = "image/png" if path.suffix.lower() == ".png" else "image/jpeg"
    except OSError:
        return ""
    return f"data:{mime};base64,{base64.b64encode(data).decode('ascii')}"


def icon_markdown(name: str, color: str = ACCENT) -> str:
    """Inline icon for expander labels, which support markdown images."""
    uri = asset_uri(name, color)
    return f"![icon]({uri})" if uri else ""


@lru_cache(maxsize=1)
def _nav_icon_css() -> str:
    home = asset_uri("map-marker-home.png")
    search = asset_uri("analyse.svg")
    return f"""
<style>
.stApp [class*="st-key-nav_"] button {{
    width: 34px !important;
    min-width: 34px !important;
    max-width: 34px !important;
    height: 34px !important;
    min-height: 34px !important;
    max-height: 34px !important;
    padding: 0 !important;
    margin: 0 !important;
    border-radius: 50% !important;
    position: relative !important;
    overflow: hidden !important;
    box-sizing: border-box !important;
    display: inline-flex !important;
    align-items: center !important;
    justify-content: center !important;
    line-height: 1 !important;
}}
.stApp [class*="st-key-nav_"] button [data-testid="stMarkdownContainer"],
.stApp [class*="st-key-nav_"] button p {{
    position: absolute !important;
    width: 1px !important;
    height: 1px !important;
    padding: 0 !important;
    margin: -1px !important;
    overflow: hidden !important;
    clip: rect(0, 0, 0, 0) !important;
    white-space: nowrap !important;
    border: 0 !important;
}}
.stApp div[class*="st-key-nav_"] button:hover,
.stApp div[class*="st-key-nav_"] button:focus {{
    background: var(--ph-elevated) !important;
    border-color: var(--ph-border-strong) !important;
}}
.stApp div[class*="st-key-nav_"] button:hover::before,
.stApp div[class*="st-key-nav_"] button:focus::before {{
    background-color: var(--ph-accent-hover) !important;
}}
.stApp [class*="st-key-nav_slate"] button::before,
.stApp [class*="st-key-nav_search"] button::before {{
    content: "";
    position: absolute !important;
    top: 50% !important;
    left: 50% !important;
    transform: translate(-50%, -50%) !important;
    width: 17px !important;
    height: 17px !important;
    background-color: {ACCENT} !important;
}}
.stApp [class*="st-key-nav_slate"] button::before {{
    -webkit-mask: url("{home}") center / contain no-repeat;
    mask: url("{home}") center / contain no-repeat;
}}
.stApp [class*="st-key-nav_search"] button::before {{
    -webkit-mask: url("{search}") center / contain no-repeat;
    mask: url("{search}") center / contain no-repeat;
}}
.stApp [class*="st-key-nav_back_slate"] button [data-testid="stIconMaterial"],
.stApp [class*="st-key-nav_back_slate"] button span[translate="no"] {{
    position: absolute !important;
    top: 50% !important;
    left: 50% !important;
    transform: translate(-50%, -50%) !important;
    color: {ACCENT} !important;
    font-size: 18px !important;
    line-height: 1 !important;
    width: 18px !important;
    height: 18px !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
}}
.stApp [class*="st-key-nav_brand"] {{
    flex: 1 1 auto !important;
    min-width: 0 !important;
}}
</style>
"""


@lru_cache(maxsize=1)
def _watermark_css() -> str:
    rules = []
    for sport, asset in (
        ("nba", "basketballwatermark.png"),
        ("nfl", "footballwatermark.png"),
        ("nhl", "hockypuckwatermark.png"),
    ):
        uri = asset_uri(asset)
        if uri:
            rules.append(f'.ph-card-watermark-{sport} {{ background-image: url("{uri}"); }}')
    if not rules:
        return ""
    return "<style>" + "".join(rules) + "</style>"


@lru_cache(maxsize=1)
def _signal_icon_css() -> str:
    """One data URI per signal icon, reused by every pill.

    The three plates are alpha-keyed crops of the neon badge set in assets/
    (64px source, 18px display). Inlined once instead of per-card, so a trends
    page carries ~34KB of base64 rather than one copy per rendered card.
    """
    rules = []
    for tone, asset in (
        ("is-over", "badge-over.png"),
        ("is-under", "badge-under.png"),
        ("is-watch", "badge-watch.png"),
    ):
        uri = asset_uri(asset)
        if uri:
            rules.append(f'.ph-signal-ic.{tone} {{ background-image: url("{uri}"); }}')
    if not rules:
        return ""
    return "<style>" + "".join(rules) + "</style>"


def inject_theme() -> None:
    st.markdown(
        BASE_CSS + _nav_icon_css() + _watermark_css() + _signal_icon_css(),
        unsafe_allow_html=True,
    )
