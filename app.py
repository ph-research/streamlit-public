from pathlib import Path

import streamlit as st

st.set_page_config(
    page_title="PropHub",
    page_icon=str(Path(__file__).parent / "assets" / "phicon.png"),
    layout="wide",
)

from components.player_dialog import maybe_render_player_card
from views import game, slate

if st.session_state.get("selected_game"):
    game.render()
else:
    slate.render()

# The popup is rendered after the page so a trigger inside any view can open it
# without an extra rerun.
maybe_render_player_card()
