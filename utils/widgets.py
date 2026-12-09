import streamlit as st


def stable_segmented_control(
    label: str,
    options,
    key: str,
    default,
    *,
    external_key: str | None = None,
    label_visibility: str = "collapsed",
    **kwargs,
):
    """Render an ``st.segmented_control`` whose value survives reruns.

    ``st.segmented_control`` has no stable identity without ``key``: Streamlit
    bakes ``default`` into the element id. When the current selection is fed
    back in as ``default`` (the usual "remember the sport / filter" pattern),
    the id changes on the run *after* every click, the browser keeps its widget
    state under the old id, and the next click is dropped -- so the user has to
    click the pill twice before it sticks.

    Pinning the widget to a stable ``key`` removes the id churn. Single-select
    button groups also clear when the active pill is clicked again; that is
    mapped back to the last real selection so a pill never disappears.

    ``external_key`` mirrors the value into a second (non-widget) session key
    that other views may read or write, e.g. ``components/cards.py`` and
    ``views/search.py`` setting ``selected_sport`` before opening a game. A
    write that lands before the widget is instantiated wins over the stored
    value; the mirror is refreshed after every render.
    """
    options = list(options)
    state = st.session_state
    last_key = f"{key}__last"

    # ``last_key`` still holds the value rendered on the previous run, so an
    # ``external_key`` that no longer matches it was written by another view.
    previous = state.get(last_key)
    external = state.get(external_key) if external_key else None
    if external in options and external != previous:
        state[key] = external

    current = state.get(key)
    last = state.get(last_key)
    if current in options:
        last = current
    elif last not in options:
        last = default
    state[last_key] = last
    if current not in options:
        # Seed the first run, or repair a cleared / stale value.
        state[key] = last

    def _restore_selection() -> None:
        # Runs before the script body, so the widget re-renders selected.
        if st.session_state.get(key) not in options:
            st.session_state[key] = st.session_state.get(last_key) or default

    choice = st.segmented_control(
        label,
        options=options,
        key=key,
        on_change=_restore_selection,
        label_visibility=label_visibility,
        **kwargs,
    )
    choice = choice if choice in options else last
    state[last_key] = choice
    if external_key:
        state[external_key] = choice
    return choice
