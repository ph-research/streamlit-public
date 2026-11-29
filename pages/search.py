from pathlib import Path

import streamlit as st

st.set_page_config(
    page_title="PropHub · Search",
    page_icon=str(Path(__file__).parent.parent / "assets" / "phicon.png"),
    layout="wide",
)

from views import search  # noqa: E402

search.render()
