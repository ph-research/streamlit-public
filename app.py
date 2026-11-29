from pathlib import Path

import streamlit as st

st.set_page_config(
    page_title="PropHub",
    page_icon=str(Path(__file__).parent / "assets" / "phicon.png"),
    layout="wide",
)

from views import game, slate

if st.session_state.get("selected_game"):
    game.render()
else:
    slate.render()
