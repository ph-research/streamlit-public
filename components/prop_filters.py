import pandas as pd
import streamlit as st

from utils.formatting import safe_str

NAME_SORT = "Name (A–Z)"


def _text_series(df: pd.DataFrame, column: str) -> pd.Series:
    if column not in df.columns:
        return pd.Series("", index=df.index, dtype="object")
    return df[column].map(safe_str)


def _numeric_series(df: pd.DataFrame, column: str) -> pd.Series:
    if column not in df.columns:
        return pd.Series(float("nan"), index=df.index)
    return pd.to_numeric(df[column], errors="coerce")


def _has_numeric(df: pd.DataFrame, column: str) -> bool:
    return _numeric_series(df, column).notna().any()


def _sort_options(df: pd.DataFrame) -> dict[str, tuple[str, bool]]:
    options: dict[str, tuple[str, bool]] = {
        NAME_SORT: ("player_name", True),
    }

    if _has_numeric(df, "line"):
        options["Line (high → low)"] = ("line", False)
        options["Line (low → high)"] = ("line", True)
    if _has_numeric(df, "season_avg"):
        options["Season avg (high → low)"] = ("season_avg", False)
    if _has_numeric(df, "l5_avg"):
        options["L5 avg (high → low)"] = ("l5_avg", False)
    if _has_numeric(df, "trend"):
        options["Trend (high → low)"] = ("trend", False)
    if _has_numeric(df, "over_hits_l5"):
        options["Over hits L5 (high → low)"] = ("over_hits_l5", False)
    if _has_numeric(df, "total_books"):
        options["Books (most → fewest)"] = ("total_books", False)

    return options


def _team_options(teams) -> list[str]:
    options: list[str] = []
    for team in teams:
        value = safe_str(team).upper()
        if value and value not in options:
            options.append(value)
    return options


def _apply(
    df: pd.DataFrame,
    team: str,
    sort_label: str,
    sort_specs: dict[str, tuple[str, bool]],
) -> pd.DataFrame:
    view = df

    teams = _text_series(view, "team_abbr").str.upper()
    view = view[teams == team.upper()]

    column, ascending = sort_specs[sort_label]

    if column == "player_name":
        view = view.sort_values(column, ascending=True, na_position="last")
    else:
        view = view.sort_values(
            [column, "player_name"],
            ascending=[ascending, True],
            na_position="last",
        )

    return view.reset_index(drop=True)


def render_prop_filters(
    df: pd.DataFrame,
    sport: str,
    schedule_id: str,
    teams,
) -> pd.DataFrame:
    """Render the inline props filter bar and return the filtered/sorted frame."""
    if df is None or df.empty:
        return df

    team_options = _team_options(teams)[:2]
    if not team_options:
        return df

    base_key = f"prop_filters_{sport}_{schedule_id}"
    team_key = f"{base_key}_team"
    sort_key = f"{base_key}_sort"

    sort_specs = _sort_options(df)
    sort_labels = list(sort_specs)

    cols = st.columns([1.2, 3.4])

    with cols[0]:
        team_choice = st.segmented_control(
            "Team filter",
            options=team_options,
            default=team_options[0],
            label_visibility="collapsed",
            key=team_key,
        )
        team_choice = team_choice or team_options[0]

    with cols[1]:
        sort_label = st.selectbox(
            "Sort",
            options=sort_labels,
            index=sort_labels.index(NAME_SORT),
            label_visibility="collapsed",
            key=sort_key,
        )

    return _apply(
        df,
        team_choice,
        sort_label,
        sort_specs,
    )
