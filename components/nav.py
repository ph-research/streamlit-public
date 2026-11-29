"""Shared PropHub top navigation bar.

Renders the brand row (logo + subtitle/meta) and compact icon actions.
The active page omits its own icon; the other pages render as icon buttons so
the bar stays a single short row on mobile instead of full-width buttons.

Usage:
    nav.render(active="slate")

For the game view, pass ``with_back=True``: a back-arrow icon returns to slate.
"""

import streamlit as st

from utils.theme import inject_theme, logo_mark

_DEFAULT_SUBTITLE = "Sports Analytics · Research"

_PAGES = (
    ("slate", "Slate", "app.py"),
    ("search", "Search", "pages/search.py"),
)


def _go(page_path: str) -> None:
    st.session_state.pop("selected_game", None)
    if page_path == "pages/search.py":
        st.session_state.setdefault("search_query", "")
        st.session_state.pop("search_selected", None)
    st.switch_page(page_path)


def _action(
    label: str,
    help_text: str,
    path: str,
    key: str,
    icon: str | None = None,
) -> None:
    if st.button(label, key=key, help=help_text, icon=icon):
        _go(path)


def render(
    active: str,
    subtitle: str = _DEFAULT_SUBTITLE,
    meta: str = "",
    with_back: bool = False,
) -> None:
    inject_theme()

    slots = [slot for slot in _PAGES if slot[0] != active]

    meta_html = f'<div class="pe-meta">{meta}</div>' if meta else ""
    subtitle_html = f'<div class="pe-subtitle">{subtitle}</div>' if subtitle else ""
    brand_html = (
        '<div class="pe-header" style="margin-bottom:0;border-bottom:none;padding-bottom:0;">'
        '<div class="pe-wordmark" style="min-width:0;">'
        "<div>"
        + logo_mark(24 if with_back else 34)
        + subtitle_html
        + "</div>"
        + meta_html
        + "</div></div>"
    )

    with st.container(
        horizontal=True,
        vertical_alignment="center",
        gap="small",
    ):
        with st.container(key="nav_brand"):
            st.markdown(brand_html, unsafe_allow_html=True)

        if with_back:
            _action(
                "Back",
                "Back to slate",
                "app.py",
                "nav_back_slate",
                icon=":material/arrow_back:",
            )

        for page_id, label, path in slots:
            _action(label, label, path, f"nav_{page_id}")
