import streamlit as st
import plotly.express as px

from src.charts import (
    create_match_timeline,
    create_passing_network,
    create_shot_map,
)
from src.data_loader import (
    build_real_player_metrics,
    build_real_team_metrics,
    get_match_metadata,
    load_statsbomb_events,
)

st.set_page_config(
    page_title="Analytics | FIFA Analytics",
    page_icon="📊",
    layout="wide",
)

events = load_statsbomb_events()
metadata = get_match_metadata(events)

team_df = build_real_team_metrics()
player_df = build_real_player_metrics()

st.title("📊 FIFA World Cup Match Analytics")
st.caption(
    f"{metadata['home_team']} vs {metadata['away_team']} | "
    "Source: StatsBomb Open Data"
)

if not events:
    st.warning(
        "Real StatsBomb data was not found. The app is currently showing "
        "demo data. Download the event JSON into data/raw/."
    )

team_a = team_df.iloc[0]
team_b = team_df.iloc[1]

st.subheader("Match overview")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Score",
        f"{int(team_a['Goals'])} - {int(team_b['Goals'])}",
    )

with col2:
    st.metric(
        "Expected Goals",
        f"{team_a['Expected Goals']:.2f} - "
        f"{team_b['Expected Goals']:.2f}",
    )

with col3:
    st.metric(
        "Shots",
        f"{int(team_a['Shots'])} - {int(team_b['Shots'])}",
    )

with col4:
    st.metric(
        "Possession Proxy",
        f"{team_a['Possession']:.1f}% - "
        f"{team_b['Possession']:.1f}%",
    )

st.divider()

st.subheader("Key match events")

timeline_chart, timeline_df = create_match_timeline(events)

if timeline_chart is None:
    st.info("Timeline events are not available for this match.")
else:
    st.plotly_chart(timeline_chart, use_container_width=True)

    with st.expander("View key events in a table"):
        st.dataframe(
            timeline_df[
                ["Minute", "Team", "Player", "Event", "Detail"]
            ],
            use_container_width=True,
            hide_index=True,
        )

st.divider()

left, right = st.columns(2)

with left:
    st.subheader("Team comparison")

    comparison_df = team_df.melt(
        id_vars="Team",
        value_vars=[
            "Goals",
            "Shots",
            "Shots on Target",
            "Expected Goals",
            "Pass Accuracy",
            "Possession",
        ],
        var_name="Metric",
        value_name="Value",
    )

    comparison_chart = px.bar(
        comparison_df,
        x="Metric",
        y="Value",
        color="Team",
        barmode="group",
        template="plotly_dark",
        title="Key match metrics",
    )

    st.plotly_chart(comparison_chart, use_container_width=True)

with right:
    st.subheader("Player impact")

    impact_chart = px.bar(
        player_df.sort_values("Impact Score"),
        x="Impact Score",
        y="Player",
        color="Team",
        orientation="h",
        template="plotly_dark",
        title="Transparent prototype impact score",
    )

    st.plotly_chart(impact_chart, use_container_width=True)

st.divider()

st.subheader("Expected-goals shot map")

available_teams = ["All Teams"] + team_df["Team"].tolist()

selected_shot_team = st.selectbox(
    "View shots for:",
    available_teams,
)

shot_map, shots_df = create_shot_map(events, selected_shot_team)

if shot_map is None:
    st.info("Shot-map data is not available for the selected match.")
else:
    st.plotly_chart(shot_map, use_container_width=True)

    shot_col1, shot_col2, shot_col3 = st.columns(3)

    with shot_col1:
        st.metric("Total shots", len(shots_df))

    with shot_col2:
        st.metric("Total xG", f"{shots_df['xG'].sum():.2f}")

    with shot_col3:
        st.metric("Goals", int(shots_df["Goal"].sum()))

    st.caption(
        "Larger circles represent higher expected-goals values. "
        "Stars represent goals. When both teams are selected, one team is "
        "flipped so that each attacks toward the opponent’s goal."
    )

st.divider()

st.subheader("Passing network")

selected_network_team = st.selectbox(
    "Select a team for passing analysis:",
    team_df["Team"].tolist(),
)

minimum_connection = st.slider(
    "Minimum completed passes for a visible connection:",
    min_value=1,
    max_value=10,
    value=3,
)

passing_network, connections_df, completed_passes_df = create_passing_network(
    events,
    selected_network_team,
    minimum_connection,
)

if passing_network is None:
    st.info("Passing-network data is not available for this team.")
else:
    st.plotly_chart(passing_network, use_container_width=True)

    network_col1, network_col2, network_col3 = st.columns(3)

    with network_col1:
        st.metric(
            "Completed passes",
            len(completed_passes_df),
        )

    with network_col2:
        st.metric(
            "Visible connections",
            len(connections_df),
        )

    with network_col3:
        st.metric(
            "Players involved",
            completed_passes_df["Passer"].nunique(),
        )

    st.caption(
        "Node size represents completed passes made. Line width represents "
        "the number of completed passes between two players. Adjust the "
        "threshold to focus on stronger connections."
    )

    with st.expander("View strongest passing connections"):
        if connections_df.empty:
            st.write(
                "No connections meet the selected minimum-pass threshold."
            )
        else:
            st.dataframe(
                connections_df.sort_values(
                    "Pass Count",
                    ascending=False,
                ),
                use_container_width=True,
                hide_index=True,
            )

st.divider()

st.subheader("Player performance table")

display_columns = [
    "Player",
    "Team",
    "Goals",
    "Assists",
    "Key Passes",
    "Shots",
    "Defensive Actions",
    "Impact Score",
]

st.dataframe(
    player_df[display_columns],
    use_container_width=True,
    hide_index=True,
)

with st.expander("How is the Impact Score calculated?"):
    st.latex(
        r"\text{Impact Score} = 3G + 2A + 0.8KP + 0.5S + 0.3DA"
    )
    st.caption(
        "G = goals, A = assists, KP = key passes, S = shots, and "
        "DA = defensive actions. This is an explainable prototype metric, "
        "not an official player-rating model."
    )

st.caption(
    "Data source: StatsBomb Open Data. This project uses public event data "
    "for educational and hackathon-prototype purposes."
)