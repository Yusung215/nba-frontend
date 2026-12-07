"""Streamlit frontend for NBA player performance analytics."""

import os

import pandas as pd
import requests
import streamlit as st


BACKEND_URL = os.getenv("BACKEND_URL", "").rstrip("/")

ANALYSIS_MODES = {
    "Season Overview": "overview",
    "Player Leaderboard": "rankings",
    "Player Comparison": "comparison",
    "Career Trends": "career",
}

METRICS = {
    "Points per Game": "pts",
    "Rebounds per Game": "reb",
    "Assists per Game": "ast",
    "True Shooting Percentage": "ts_pct",
}


def request_analysis(uploaded_file, **params):
    """Send the uploaded CSV and analysis options to the backend."""
    try:
        response = requests.post(
            f"{BACKEND_URL}/predict",
            params=params,
            files={
                "file": (
                    uploaded_file.name,
                    uploaded_file.getvalue(),
                    "text/csv",
                )
            },
            timeout=30,
        )
    except requests.exceptions.RequestException as error:
        st.error(f"Cannot connect to backend: {error}")
        st.stop()

    try:
        result = response.json()
    except ValueError:
        st.error("The backend did not return valid JSON.")
        st.stop()

    if not response.ok:
        detail = (
            result.get("detail", result)
            if isinstance(result, dict)
            else result
        )
        st.error(f"Backend error ({response.status_code}): {detail}")
        st.stop()

    return result


st.set_page_config(
    page_title="NBA Analytics",
    page_icon="🏀",
    layout="wide",
)

st.title("NBA Player Performance Analytics")

st.write(
    "Upload an NBA player-season CSV file to explore "
    "player performance and historical statistics."
)

if not BACKEND_URL:
    st.error("Please configure the BACKEND_URL environment variable.")
    st.stop()

uploaded_file = st.file_uploader(
    "Upload NBA CSV",
    type=["csv"],
)

if uploaded_file is None:
    st.info("Please upload a CSV file to begin.")
    st.stop()

catalog = request_analysis(uploaded_file, analysis="catalog")

selected_mode = st.selectbox(
    "Analysis Type",
    list(ANALYSIS_MODES),
)

analysis = ANALYSIS_MODES[selected_mode]
options = {"analysis": analysis}

if analysis != "career":
    seasons = catalog["seasons"]

    season = st.selectbox(
        "Season",
        seasons,
        index=len(seasons) - 1,
    )

    options["season"] = season

if analysis == "rankings":
    metric_label = st.selectbox(
        "Ranking Metric",
        list(METRICS),
    )

    options["metric"] = METRICS[metric_label]

    options["min_games"] = st.number_input(
        "Minimum Games Played",
        min_value=1,
        value=30,
        step=1,
    )

    options["top_n"] = st.selectbox(
        "Number of Players",
        [5, 10, 20],
        index=1,
    )

elif analysis == "comparison":
    players = catalog["players_by_season"][season]

    if len(players) < 2:
        st.warning("This season has fewer than two player names.")
        st.stop()

    player_a = st.selectbox("Player A", players)

    player_b = st.selectbox(
        "Player B",
        [player for player in players if player != player_a],
    )

    options["player_a"] = player_a
    options["player_b"] = player_b

elif analysis == "career":
    options["player_name"] = st.selectbox(
        "Player",
        catalog["player_names"],
    )

result = request_analysis(uploaded_file, **options)

st.divider()
st.subheader(selected_mode)

if analysis == "overview":
    col1, col2, col3 = st.columns(3)

    col1.metric("Player Records", result["player_records"])
    col2.metric("Teams", result["team_count"])
    col3.metric("Average Age", f"{result['average_age']:.2f}")

    st.dataframe(pd.DataFrame([result]), hide_index=True)

    chart_data = pd.DataFrame(
        {
            "Metric": ["PTS", "REB", "AST"],
            "Average": [
                result["average_pts"],
                result["average_reb"],
                result["average_ast"],
            ],
        }
    )

    st.bar_chart(chart_data, x="Metric", y="Average")

    st.caption("Statistics are unweighted averages of player records.")

else:
    if not result:
        st.warning("No players meet the selected conditions.")
        st.stop()

    table = pd.DataFrame(result)
    st.dataframe(table, hide_index=True)

    if analysis == "rankings":
        chart_data = table.copy()
        chart_data.index = range(1, len(table) + 1)
        chart_data.index.name = "Rank"

        st.bar_chart(chart_data[options["metric"]])

        st.caption(
            "Chart positions follow the ranking order in the table. "
            "The minimum-games filter is not an official NBA rule."
        )

    elif analysis == "comparison":
        st.bar_chart(
            table,
            x="player_name",
            y=["pts", "reb", "ast"],
            stack=False,
        )

    elif analysis == "career":
        st.line_chart(
            table,
            x="season",
            y=["pts", "reb", "ast"],
        )

        st.caption("Only seasons recorded in the uploaded dataset are shown.")

st.caption(
    "TS% is represented as a decimal ratio. "
    "Player identity may be ambiguous because the dataset has no unique player ID."
)
