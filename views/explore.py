"""Slate screener.

One sortable, filterable row per player/market on today's slate. The data
comes from ``explore.ndjson``: form, hit rate against tonight's line, role
share, matchup and game script in one flat table. Clicking a row opens the
player's game.

The same view serves NBA and NFL. Sport-specific columns are added only when
the export carries them, so a missing column never breaks the table.
"""

import pandas as pd
import streamlit as st

from data.loaders import load_explore
from utils.formatting import safe_str
from utils.player_card import request_player_card
from utils.search import normalize
from utils.theme import ACCENT, DIM, TEXT

# (column, ascending) — shared across sports.
BASE_SORTS: dict[str, tuple[str, bool]] = {
    "Hit rate · season": ("hit_rate", False),
    "Hit rate · last 10": ("hit_rate_l10", False),
    "Line gap · L5 vs line": ("line_gap_z", False),
    "Form · L5 vs season": ("form_z", False),
    "Best matchup · DvP rank": ("dvp_rank", True),
    "Line · high to low": ("line", False),
    "Books · most to fewest": ("total_books", False),
}

# Extra sorts, available only when the export carries the column.
EXTRA_SORTS: dict[str, tuple[str, bool]] = {
    "Minutes gap · needed vs L5": ("minutes_gap", True),
    "Usage · high to low": ("usage_pct", False),
    "TOI gap · needed vs L5": ("toi_for_line", True),
    "TOI · high to low": ("toi_l5", False),
    "PP TOI · high to low": ("pp_toi", False),
    "SAT % · high to low": ("sat_pct", False),
    "SH % · high to low": ("sh_pct", False),
    "QS % · high to low": ("qs_pct", False),
    "Snap share · high to low": ("snap_pct_l5", False),
    "Expected TD · high to low": ("exp_td_pg", False),
    "Separation · high to low": ("separation", False),
    "Coverage YPT allowed · high to low": ("cov_yds_per_target", False),
    "Blitz faced · high to low": ("blitz_rate", False),
}

GRADE_ORDER = ["A+", "A", "B+", "B", "C+", "C", "D", "F"]


def _available_sorts(df: pd.DataFrame) -> dict[str, tuple[str, bool]]:
    sorts = {label: spec for label, spec in BASE_SORTS.items() if spec[0] in df.columns}
    for label, spec in EXTRA_SORTS.items():
        if spec[0] in df.columns:
            sorts[label] = spec
    return sorts


def _header(count: int, games: int) -> None:
    meta = f"{count} props · {games} games" if count else "no props"
    st.markdown(
        '<div style="display:flex;align-items:baseline;gap:10px;margin:6px 0 14px;">'
        f'<span style="width:3px;height:14px;background:{ACCENT};border-radius:2px;"></span>'
        f'<span style="font-family:Syne,sans-serif;font-size:16px;font-weight:800;'
        f'color:{TEXT};">Screen</span>'
        f'<span style="font-family:\'DM Mono\',monospace;font-size:10px;color:{DIM};'
        f'letter-spacing:0.08em;text-transform:uppercase;">{meta}</span>'
        "</div>",
        unsafe_allow_html=True,
    )


def _display_frame(view: pd.DataFrame) -> pd.DataFrame:
    """Build the table, adding sport-specific columns only when present."""
    data: dict[str, pd.Series] = {
        "Player": view["player_name"],
        "Team": view["team_abbr"],
        "Opp": view["opponent_abbr"],
        "Pos": view["position"],
        "Market": view["market_label"],
        "Line": view["line"],
        "Hit %": view["hit_rate"],
        "L10 %": view["hit_rate_l10"],
        "Avg": view["season_avg"],
        "L5": view["l5_avg"],
        "L10": view["l10_avg"],
        "Trend": view["trend"],
    }

    if "per36" in view.columns:
        data["P/36"] = view["per36"]
    if "per60" in view.columns:
        data["P/60"] = view["per60"]
    if "pp_toi" in view.columns:
        data["PP TOI"] = view["pp_toi"]
    if "sat_pct" in view.columns:
        data["SAT %"] = view["sat_pct"]
    if "sh_pct" in view.columns:
        data["SH %"] = view["sh_pct"]
    if "qs_pct" in view.columns:
        data["QS %"] = view["qs_pct"]
    if "usage_pct" in view.columns:
        data["USG %"] = view["usage_pct"]
    if "normal_over_prob" in view.columns:
        data["Model %"] = view["normal_over_prob"] * 100
    if "min_l5" in view.columns:
        data["Min L5"] = view["min_l5"]
    if "minutes_for_line" in view.columns:
        data["Need"] = view["minutes_for_line"]
    if "toi_l5" in view.columns:
        data["TOI L5"] = view["toi_l5"]
    if "toi_for_line" in view.columns:
        data["TOI need"] = view["toi_for_line"]

    if "snap_pct_l5" in view.columns:
        data["Snap %"] = view["snap_pct_l5"] * 100
    if "exp_td_pg" in view.columns:
        data["xTD"] = view["exp_td_pg"]
    if "td_prob" in view.columns:
        data["TD %"] = view["td_prob"] * 100
    if "rz_touches_pg" in view.columns:
        data["RZ/g"] = view["rz_touches_pg"]
    if "separation" in view.columns:
        data["Sep"] = view["separation"]
    if "cov_yds_per_target" in view.columns:
        data["Cov YPT"] = view["cov_yds_per_target"]
    if "blitz_rate" in view.columns:
        data["Blitz %"] = view["blitz_rate"] * 100

    data["DvP"] = view["dvp_grade"].fillna("—")
    data["Rank"] = view["dvp_rank"]
    data["Spread"] = view["game_spread"]
    data["Risk"] = view["blowout_risk"].fillna("—")
    data["Books"] = view["total_books"]
    data["O best"] = view["over_best_odds"]
    data["n"] = view["decided_season"]
    return pd.DataFrame(data)


def _table_config(columns: list[str]) -> dict:
    config: dict = {
        "Player": st.column_config.TextColumn(width="medium"),
        "Team": st.column_config.TextColumn(width="small"),
        "Opp": st.column_config.TextColumn(width="small"),
        "Pos": st.column_config.TextColumn(width="small"),
        "Market": st.column_config.TextColumn(width="small"),
        "Line": st.column_config.NumberColumn(format="%.2f"),
        "Hit %": st.column_config.ProgressColumn(
            "Hit %", min_value=0, max_value=100, format="%.0f%%"
        ),
        "L10 %": st.column_config.NumberColumn(format="%.0f%%"),
        "Avg": st.column_config.NumberColumn(format="%.1f"),
        "L5": st.column_config.NumberColumn(format="%.1f"),
        "L10": st.column_config.NumberColumn(format="%.1f"),
        "Trend": st.column_config.NumberColumn(format="%+.2f"),
        "P/36": st.column_config.NumberColumn(format="%.1f"),
        "P/60": st.column_config.NumberColumn(format="%.1f"),
        "PP TOI": st.column_config.NumberColumn(format="%.1f"),
        "SAT %": st.column_config.NumberColumn(format="%.1f%%"),
        "SH %": st.column_config.NumberColumn(format="%.1f%%"),
        "QS %": st.column_config.NumberColumn(format="%.0f%%"),
        "USG %": st.column_config.NumberColumn(format="%.1f%%"),
        "Model %": st.column_config.NumberColumn(format="%.0f%%"),
        "Min L5": st.column_config.NumberColumn(format="%.1f"),
        "Need": st.column_config.NumberColumn(format="%.1f"),
        "TOI L5": st.column_config.NumberColumn(format="%.1f"),
        "TOI need": st.column_config.NumberColumn(format="%.1f"),
        "Snap %": st.column_config.NumberColumn(format="%.0f%%"),
        "xTD": st.column_config.NumberColumn(format="%.2f"),
        "TD %": st.column_config.NumberColumn(format="%.0f%%"),
        "RZ/g": st.column_config.NumberColumn(format="%.1f"),
        "Sep": st.column_config.NumberColumn(format="%.1f"),
        "Cov YPT": st.column_config.NumberColumn(format="%.1f"),
        "Blitz %": st.column_config.NumberColumn(format="%.0f%%"),
        "DvP": st.column_config.TextColumn(width="small"),
        "Rank": st.column_config.NumberColumn(format="%.0f"),
        "Spread": st.column_config.NumberColumn(format="%+.1f"),
        "Risk": st.column_config.TextColumn(width="small"),
        "Books": st.column_config.NumberColumn(format="%.0f"),
        "O best": st.column_config.NumberColumn(format="%+.0f"),
        "n": st.column_config.NumberColumn("n", format="%.0f"),
    }
    return {key: value for key, value in config.items() if key in columns}


def render(sport: str) -> None:
    try:
        df = load_explore(sport)
    except Exception:
        st.error(f"Could not load the {sport} screener export.")
        return

    if df is None or df.empty:
        st.info(
            f"No {sport} screener export yet. The screener is published after "
            "the first props refresh on a slate day."
        )
        return

    df = df.copy()
    if "minutes_for_line" in df.columns and "min_l5" in df.columns:
        df["minutes_gap"] = df["minutes_for_line"] - df["min_l5"]
    df["_name"] = df["player_name"].fillna("").map(normalize)

    games = df["game_id"].nunique()
    _header(len(df), games)

    sorts = _available_sorts(df)

    filter_cols = st.columns([2.0, 1.1, 1.0, 1.0], gap="small")
    with filter_cols[0]:
        query = st.text_input(
            "Search players",
            key=f"screen_query_{sport}",
            placeholder="Search a player…",
            label_visibility="collapsed",
        )
    with filter_cols[1]:
        markets = sorted(df["market_label"].dropna().unique().tolist())
        market_choice = st.selectbox(
            "Market",
            ["All markets", *markets],
            key=f"screen_market_{sport}",
            label_visibility="collapsed",
        )
    with filter_cols[2]:
        teams = sorted(df["team_abbr"].dropna().unique().tolist())
        team_choice = st.selectbox(
            "Team",
            ["All teams", *teams],
            key=f"screen_team_{sport}",
            label_visibility="collapsed",
        )
    with filter_cols[3]:
        sort_label = st.selectbox(
            "Sort",
            list(sorts),
            key=f"screen_sort_{sport}",
            label_visibility="collapsed",
        )

    filter_cols_2 = st.columns([1.2, 1.0, 1.0, 1.1], gap="small")
    with filter_cols_2[0]:
        min_hit = st.slider(
            "Min hit rate",
            min_value=0,
            max_value=100,
            value=0,
            step=5,
            key=f"screen_hit_{sport}",
        )
    with filter_cols_2[1]:
        min_games = st.slider(
            "Min games",
            min_value=0,
            max_value=20,
            value=5,
            step=1,
            key=f"screen_games_{sport}",
        )
    with filter_cols_2[2]:
        grades = st.multiselect(
            "Matchup",
            GRADE_ORDER,
            default=[],
            key=f"screen_grade_{sport}",
            placeholder="Any matchup",
        )
    with filter_cols_2[3]:
        hide_blowout = st.checkbox(
            "Hide high blowout risk",
            value=False,
            key=f"screen_blowout_{sport}",
        )

    view = df
    normalized = normalize(query)
    if normalized:
        view = view[view["_name"].str.contains(normalized, na=False)]
    if market_choice != "All markets":
        view = view[view["market_label"] == market_choice]
    if team_choice != "All teams":
        view = view[view["team_abbr"] == team_choice]
    if min_hit > 0:
        view = view[view["hit_rate"].fillna(-1) >= min_hit]
    if min_games > 0:
        view = view[view["decided_season"].fillna(0) >= min_games]
    if grades:
        view = view[view["dvp_grade"].isin(grades)]
    if hide_blowout:
        view = view[view["blowout_risk"] != "HIGH"]

    if view.empty:
        st.warning("No props match these filters.")
        return

    sort_col, ascending = sorts[sort_label]
    sort_cols = [sort_col, "player_name"]
    ascending_flags = [ascending, True]
    if sort_col in ("hit_rate", "hit_rate_l10"):
        # Rank bigger samples first when hit rates tie.
        sort_cols.insert(1, "decided_season")
        ascending_flags.insert(1, False)

    view = (
        view.sort_values(sort_cols, ascending=ascending_flags, na_position="last")
        .reset_index(drop=True)
    )

    display = _display_frame(view)

    st.caption(
        f"{len(display)} of {len(df)} props · hit % is over/decided this season "
        "against tonight's line · click a row to open the game"
    )

    table_key = f"screen_table_{sport}"
    # A selection survives reruns and would bounce the user straight back into
    # the game they just left. Clear it before the table is re-created.
    if st.session_state.pop("screen_clear_selection", False):
        st.session_state.pop(table_key, None)

    selection = st.dataframe(
        display,
        hide_index=True,
        width="stretch",
        height=min(720, 38 * len(display) + 40),
        on_select="rerun",
        selection_mode="single-row",
        column_config=_table_config(display.columns.tolist()),
        key=table_key,
    )

    try:
        selected_rows = selection.selection.rows
    except AttributeError:
        selected_rows = []

    if selected_rows:
        row = view.iloc[selected_rows[0]]
        player_id = safe_str(row.get("player_id"))
        if player_id:
            # Re-render with the selection cleared on the next run, so closing
            # the popup does not immediately reopen it.
            st.session_state["screen_clear_selection"] = True
            request_player_card(
                sport,
                player_id,
                row.get("game_id"),
                row.get("market"),
            )
