"""Shared state for the player card popup.

Triggers only write a request; `app.py` renders the dialog after the page so
the popup can be opened from any view without extra reruns.
"""

import streamlit as st

REQUEST_KEY = "player_card_request"


def request_player_card(sport, player_id, game_id=None, market=None) -> None:
    if player_id in (None, ""):
        return
    st.session_state[REQUEST_KEY] = {
        "sport": str(sport or "NBA"),
        "player_id": str(player_id),
        "game_id": str(game_id) if game_id not in (None, "") else None,
        "market": str(market) if market not in (None, "") else None,
    }


def get_request() -> dict | None:
    return st.session_state.get(REQUEST_KEY)


def close_player_card() -> None:
    st.session_state.pop(REQUEST_KEY, None)
