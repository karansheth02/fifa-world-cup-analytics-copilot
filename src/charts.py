import pandas as pd
import plotly.graph_objects as go


PITCH_LENGTH = 120
PITCH_WIDTH = 80


def build_shot_dataframe(events):
    records = []

    for event in events:
        if event.get("type", {}).get("name") != "Shot":
            continue

        location = event.get("location", [])

        if len(location) < 2:
            continue

        shot_data = event.get("shot", {})
        outcome = shot_data.get("outcome", {}).get("name", "Unknown")
        team = event.get("team", {}).get("name", "Unknown Team")
        player = event.get("player", {}).get("name", "Unknown Player")

        records.append(
            {
                "Team": team,
                "Player": player,
                "Minute": event.get("minute", 0),
                "X": location[0],
                "Y": location[1],
                "xG": shot_data.get("statsbomb_xg", 0),
                "Outcome": outcome,
                "Goal": outcome == "Goal",
            }
        )

    return pd.DataFrame(records)


def add_pitch_lines(fig):
    line_style = {"color": "#D9D9D9", "width": 2}

    fig.add_shape(
        type="rect",
        x0=0,
        y0=0,
        x1=PITCH_LENGTH,
        y1=PITCH_WIDTH,
        line=line_style,
    )

    fig.add_shape(
        type="line",
        x0=PITCH_LENGTH / 2,
        y0=0,
        x1=PITCH_LENGTH / 2,
        y1=PITCH_WIDTH,
        line=line_style,
    )

    fig.add_shape(
        type="circle",
        x0=(PITCH_LENGTH / 2) - 10,
        y0=(PITCH_WIDTH / 2) - 10,
        x1=(PITCH_LENGTH / 2) + 10,
        y1=(PITCH_LENGTH / 2) + 10,
        line=line_style,
    )

    fig.add_shape(
        type="rect",
        x0=0,
        y0=18,
        x1=18,
        y1=62,
        line=line_style,
    )

    fig.add_shape(
        type="rect",
        x0=102,
        y0=18,
        x1=120,
        y1=62,
        line=line_style,
    )

    fig.add_shape(
        type="rect",
        x0=0,
        y0=30,
        x1=6,
        y1=50,
        line=line_style,
    )

    fig.add_shape(
        type="rect",
        x0=114,
        y0=30,
        x1=120,
        y1=50,
        line=line_style,
    )

    fig.add_shape(
        type="circle",
        x0=(PITCH_LENGTH / 2) - 1,
        y0=(PITCH_WIDTH / 2) - 1,
        x1=(PITCH_LENGTH / 2) + 1,
        y1=(PITCH_WIDTH / 2) + 1,
        fillcolor="#D9D9D9",
        line=line_style,
    )

    return fig


def create_shot_map(events, selected_team="All Teams"):
    shots_df = build_shot_dataframe(events)

    if shots_df.empty:
        return None, shots_df

    teams = shots_df["Team"].dropna().unique().tolist()

    if selected_team != "All Teams":
        shots_df = shots_df[shots_df["Team"] == selected_team].copy()
        shots_df["Plot X"] = shots_df["X"]
        shots_df["Plot Y"] = PITCH_WIDTH - shots_df["Y"]
    else:
        shots_df = shots_df.copy()

        if len(teams) >= 2:
            first_team = teams[0]
            shots_df["Plot X"] = shots_df["X"]
            shots_df["Plot Y"] = PITCH_WIDTH - shots_df["Y"]

            second_team_mask = shots_df["Team"] == teams[1]
            shots_df.loc[second_team_mask, "Plot X"] = (
                PITCH_LENGTH - shots_df.loc[second_team_mask, "X"]
            )
            shots_df.loc[second_team_mask, "Plot Y"] = (
                shots_df.loc[second_team_mask, "Y"]
            )
        else:
            shots_df["Plot X"] = shots_df["X"]
            shots_df["Plot Y"] = PITCH_WIDTH - shots_df["Y"]

    fig = go.Figure()
    fig = add_pitch_lines(fig)

    for team in shots_df["Team"].unique():
        team_shots = shots_df[shots_df["Team"] == team]

        goal_shots = team_shots[team_shots["Goal"]]
        non_goal_shots = team_shots[~team_shots["Goal"]]

        hover_template = (
            "<b>%{customdata[0]}</b><br>"
            "Player: %{customdata[1]}<br>"
            "Minute: %{customdata[2]}'<br>"
            "xG: %{customdata[3]:.2f}<br>"
            "Outcome: %{customdata[4]}"
            "<extra></extra>"
        )

        fig.add_trace(
            go.Scatter(
                x=non_goal_shots["Plot X"],
                y=non_goal_shots["Plot Y"],
                mode="markers",
                name=f"{team} shots",
                marker={
                    "size": (non_goal_shots["xG"] * 42) + 9,
                    "opacity": 0.55,
                    "line": {"width": 1, "color": "#FFFFFF"},
                },
                customdata=non_goal_shots[
                    ["Team", "Player", "Minute", "xG", "Outcome"]
                ].values,
                hovertemplate=hover_template,
            )
        )

        if not goal_shots.empty:
            fig.add_trace(
                go.Scatter(
                    x=goal_shots["Plot X"],
                    y=goal_shots["Plot Y"],
                    mode="markers+text",
                    name=f"{team} goals",
                    text=["GOAL"] * len(goal_shots),
                    textposition="top center",
                    marker={
                        "size": (goal_shots["xG"] * 42) + 13,
                        "symbol": "star",
                        "line": {"width": 2, "color": "#FFFFFF"},
                    },
                    customdata=goal_shots[
                        ["Team", "Player", "Minute", "xG", "Outcome"]
                    ].values,
                    hovertemplate=hover_template,
                )
            )

    fig.update_layout(
        title="Shot Map: marker size represents expected goals (xG)",
        template="plotly_dark",
        height=620,
        paper_bgcolor="#0E1117",
        plot_bgcolor="#176B3A",
        legend_title_text="Team / outcome",
        margin={"l": 20, "r": 20, "t": 70, "b": 20},
    )

    fig.update_xaxes(
        range=[-5, PITCH_LENGTH + 5],
        visible=False,
        fixedrange=True,
    )

    fig.update_yaxes(
        range=[-5, PITCH_WIDTH + 5],
        visible=False,
        fixedrange=True,
        scaleanchor="x",
        scaleratio=1,
    )

    return fig, shots_df


def build_timeline_dataframe(events):
    records = []

    for event in events:
        event_type = event.get("type", {}).get("name")
        team = event.get("team", {}).get("name", "Unknown Team")
        player = event.get("player", {}).get("name", "Unknown Player")
        minute = event.get("minute", 0)
        second = event.get("second", 0)

        if event_type == "Shot":
            shot_outcome = event.get("shot", {}).get("outcome", {}).get("name")

            if shot_outcome == "Goal":
                records.append(
                    {
                        "Minute": minute,
                        "Second": second,
                        "Team": team,
                        "Player": player,
                        "Event": "Goal",
                        "Symbol": "⚽",
                        "Detail": f"{player} scored for {team}",
                    }
                )

        elif event_type == "Bad Behaviour":
            card = event.get("bad_behaviour", {}).get("card", {}).get("name")

            if card:
                records.append(
                    {
                        "Minute": minute,
                        "Second": second,
                        "Team": team,
                        "Player": player,
                        "Event": card,
                        "Symbol": "🟨" if "Yellow" in card else "🟥",
                        "Detail": f"{player} received {card}",
                    }
                )

        elif event_type == "Foul Committed":
            card = event.get("foul_committed", {}).get("card", {}).get("name")

            if card:
                records.append(
                    {
                        "Minute": minute,
                        "Second": second,
                        "Team": team,
                        "Player": player,
                        "Event": card,
                        "Symbol": "🟨" if "Yellow" in card else "🟥",
                        "Detail": f"{player} received {card}",
                    }
                )

        elif event_type == "Substitution":
            replacement = event.get("substitution", {}).get(
                "replacement", {}
            ).get("name", "Unknown Player")

            records.append(
                {
                    "Minute": minute,
                    "Second": second,
                    "Team": team,
                    "Player": player,
                    "Event": "Substitution",
                    "Symbol": "🔁",
                    "Detail": f"{player} was replaced by {replacement}",
                }
            )

    timeline_df = pd.DataFrame(records)

    if timeline_df.empty:
        return timeline_df

    return timeline_df.sort_values(
        ["Minute", "Second"],
        ascending=True,
    ).reset_index(drop=True)


def create_match_timeline(events):
    timeline_df = build_timeline_dataframe(events)

    if timeline_df.empty:
        return None, timeline_df

    fig = go.Figure()

    teams = timeline_df["Team"].unique().tolist()
    y_positions = {
        team: len(teams) - index
        for index, team in enumerate(teams)
    }

    timeline_df["Y"] = timeline_df["Team"].map(y_positions)

    fig.add_shape(
        type="line",
        x0=0,
        y0=0,
        x1=90,
        y1=0,
        line={"color": "#A0A0A0", "width": 2},
    )

    for event_name in timeline_df["Event"].unique():
        subset = timeline_df[timeline_df["Event"] == event_name]

        fig.add_trace(
            go.Scatter(
                x=subset["Minute"],
                y=subset["Y"],
                mode="markers+text",
                name=event_name,
                text=subset["Symbol"],
                textposition="top center",
                marker={"size": 14, "opacity": 0},
                customdata=subset[
                    ["Team", "Player", "Event", "Detail"]
                ].values,
                hovertemplate=(
                    "<b>%{customdata[0]}</b><br>"
                    "Minute: %{x}'<br>"
                    "Player: %{customdata[1]}<br>"
                    "Event: %{customdata[2]}<br>"
                    "%{customdata[3]}"
                    "<extra></extra>"
                ),
            )
        )

    fig.update_layout(
        title="Key Match Events Timeline",
        template="plotly_dark",
        height=330,
        paper_bgcolor="#0E1117",
        plot_bgcolor="#0E1117",
        margin={"l": 20, "r": 20, "t": 60, "b": 35},
        legend_title_text="Event type",
    )

    fig.update_xaxes(
        title="Match minute",
        range=[0, 95],
        dtick=15,
        gridcolor="#333333",
    )

    fig.update_yaxes(
        tickvals=list(y_positions.values()),
        ticktext=list(y_positions.keys()),
        visible=True,
        gridcolor="#333333",
        zeroline=False,
    )

    return fig, timeline_df


def build_pass_dataframe(events, selected_team):
    records = []

    for event in events:
        if event.get("type", {}).get("name") != "Pass":
            continue

        team = event.get("team", {}).get("name")

        if team != selected_team:
            continue

        pass_data = event.get("pass", {})
        recipient = pass_data.get("recipient", {}).get("name")
        passer = event.get("player", {}).get("name")
        location = event.get("location", [])
        end_location = pass_data.get("end_location", [])

        if not passer or not recipient:
            continue

        if len(location) < 2 or len(end_location) < 2:
            continue

        if "outcome" in pass_data:
            continue

        records.append(
            {
                "Passer": passer,
                "Recipient": recipient,
                "Start X": location[0],
                "Start Y": location[1],
                "End X": end_location[0],
                "End Y": end_location[1],
            }
        )

    return pd.DataFrame(records)


def create_passing_network(events, selected_team, minimum_connection=3):
    passes_df = build_pass_dataframe(events, selected_team)

    if passes_df.empty:
        return None, pd.DataFrame(), passes_df

    player_positions = (
        pd.concat(
            [
                passes_df.rename(
                    columns={
                        "Passer": "Player",
                        "Start X": "X",
                        "Start Y": "Y",
                    }
                )[["Player", "X", "Y"]],
                passes_df.rename(
                    columns={
                        "Recipient": "Player",
                        "End X": "X",
                        "End Y": "Y",
                    }
                )[["Player", "X", "Y"]],
            ]
        )
        .groupby("Player", as_index=False)
        .agg({"X": "mean", "Y": "mean"})
    )

    player_pass_counts = (
        passes_df.groupby("Passer")
        .size()
        .reset_index(name="Passes Made")
        .rename(columns={"Passer": "Player"})
    )

    player_positions = player_positions.merge(
        player_pass_counts,
        on="Player",
        how="left",
    )

    connections = (
        passes_df.groupby(["Passer", "Recipient"])
        .size()
        .reset_index(name="Pass Count")
    )

    connections = connections[
        connections["Pass Count"] >= minimum_connection
    ].copy()

    fig = go.Figure()
    fig = add_pitch_lines(fig)

    positions_lookup = player_positions.set_index("Player")

    for _, connection in connections.iterrows():
        passer = connection["Passer"]
        recipient = connection["Recipient"]

        if passer not in positions_lookup.index:
            continue

        if recipient not in positions_lookup.index:
            continue

        passer_position = positions_lookup.loc[passer]
        recipient_position = positions_lookup.loc[recipient]

        fig.add_trace(
            go.Scatter(
                x=[passer_position["X"], recipient_position["X"]],
                y=[
                    PITCH_WIDTH - passer_position["Y"],
                    PITCH_WIDTH - recipient_position["Y"],
                ],
                mode="lines",
                line={
                    "width": min(connection["Pass Count"] * 0.55, 8),
                    "color": "rgba(101, 194, 255, 0.45)",
                },
                hoverinfo="text",
                text=(
                    f"{passer} → {recipient}<br>"
                    f"Completed passes: {connection['Pass Count']}"
                ),
                showlegend=False,
            )
        )

    fig.add_trace(
        go.Scatter(
            x=player_positions["X"],
            y=PITCH_WIDTH - player_positions["Y"],
            mode="markers+text",
            text=player_positions["Player"].str.split().str[-1],
            textposition="top center",
            textfont={"color": "#FFFFFF", "size": 11},
            marker={
                "size": (player_positions["Passes Made"] * 0.55) + 12,
                "color": "#1F77B4",
                "opacity": 0.9,
                "line": {"width": 2, "color": "#FFFFFF"},
            },
            customdata=player_positions[
                ["Player", "Passes Made"]
            ].values,
            hovertemplate=(
                "<b>%{customdata[0]}</b><br>"
                "Completed passes made: %{customdata[1]}"
                "<extra></extra>"
            ),
            name=selected_team,
        )
    )

    fig.update_layout(
        title=(
            f"{selected_team} Passing Network "
            f"(connections: {minimum_connection}+ completed passes)"
        ),
        template="plotly_dark",
        height=630,
        paper_bgcolor="#0E1117",
        plot_bgcolor="#176B3A",
        margin={"l": 20, "r": 20, "t": 70, "b": 20},
        showlegend=False,
    )

    fig.update_xaxes(
        range=[-5, PITCH_LENGTH + 5],
        visible=False,
        fixedrange=True,
    )

    fig.update_yaxes(
        range=[-5, PITCH_WIDTH + 5],
        visible=False,
        fixedrange=True,
        scaleanchor="x",
        scaleratio=1,
    )

    return fig, connections, passes_df