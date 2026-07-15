from src.data_loader import (
    build_real_player_metrics,
    build_real_team_metrics,
    get_match_metadata,
    load_statsbomb_events,
)


def get_match_context():
    events = load_statsbomb_events()
    metadata = get_match_metadata(events)
    team_df = build_real_team_metrics()
    player_df = build_real_player_metrics()

    return events, metadata, team_df, player_df


def get_match_facts():
    _, metadata, team_df, player_df = get_match_context()

    home_team = metadata["home_team"]
    away_team = metadata["away_team"]

    home = team_df.loc[team_df["Team"] == home_team].iloc[0]
    away = team_df.loc[team_df["Team"] == away_team].iloc[0]

    top_player = player_df.iloc[0]
    top_scorers = player_df[player_df["Goals"] > 0].sort_values(
        ["Goals", "Impact Score"],
        ascending=False,
    )

    return {
        "metadata": metadata,
        "team_df": team_df,
        "player_df": player_df,
        "home": home,
        "away": away,
        "top_player": top_player,
        "top_scorers": top_scorers,
    }


def format_match_evidence(facts):
    home = facts["home"]
    away = facts["away"]

    return (
        f"**Evidence used:** {home['Team']} {int(home['Goals'])}-"
        f"{int(away['Goals'])} {away['Team']} | "
        f"xG: {home['Expected Goals']:.2f}-{away['Expected Goals']:.2f} | "
        f"Shots: {int(home['Shots'])}-{int(away['Shots'])} | "
        f"Completed-pass proxy: {home['Possession']:.1f}% - "
        f"{away['Possession']:.1f}%."
    )


def match_summary():
    facts = get_match_facts()
    home = facts["home"]
    away = facts["away"]

    return (
        f"**Match summary:** {home['Team']} played {away['Team']} and the "
        f"final score was **{int(home['Goals'])}-{int(away['Goals'])}**. "
        f"They created {home['Expected Goals']:.2f} and "
        f"{away['Expected Goals']:.2f} expected goals respectively, from "
        f"{int(home['Shots'])} and {int(away['Shots'])} shots.\n\n"
        f"{format_match_evidence(facts)}"
    )


def why_winner_won():
    facts = get_match_facts()
    team_df = facts["team_df"]

    winner = team_df.loc[team_df["Goals"].idxmax()]
    other = team_df.loc[team_df["Goals"].idxmin()]

    if winner["Goals"] == other["Goals"]:
        return (
            "**The match finished level.**\n\n"
            f"{winner['Team']} generated {winner['Expected Goals']:.2f} xG "
            f"from {int(winner['Shots'])} shots, while {other['Team']} generated "
            f"{other['Expected Goals']:.2f} xG from {int(other['Shots'])} shots. "
            "The available event data does not support naming one team as the winner."
        )

    xg_difference = winner["Expected Goals"] - other["Expected Goals"]
    shot_difference = winner["Shots"] - other["Shots"]

    return (
        f"**{winner['Team']} won through execution in decisive moments.**\n\n"
        f"They scored {int(winner['Goals'])} goal(s), created "
        f"{winner['Expected Goals']:.2f} xG, and took "
        f"{int(winner['Shots'])} shots. {other['Team']} scored "
        f"{int(other['Goals'])} goal(s), produced "
        f"{other['Expected Goals']:.2f} xG, and took "
        f"{int(other['Shots'])} shots.\n\n"
        f"The xG difference was {xg_difference:.2f}, and the shot difference "
        f"was {shot_difference:+.0f} in favor of {winner['Team']}. "
        f"**Takeaway:** the final score reflects both chance creation and "
        f"finishing, not just one possession or passing statistic.\n\n"
        f"{format_match_evidence(facts)}"
    )


def top_player_insight():
    facts = get_match_facts()
    top_player = facts["top_player"]

    return (
        f"**{top_player['Player']} was the highest-impact player in the "
        f"prototype model.**\n\n"
        f"Team: {top_player['Team']}  \n"
        f"Goals: {int(top_player['Goals'])}  \n"
        f"Assists: {int(top_player['Assists'])}  \n"
        f"Key passes: {int(top_player['Key Passes'])}  \n"
        f"Shots: {int(top_player['Shots'])}  \n"
        f"Defensive actions: {int(top_player['Defensive Actions'])}  \n"
        f"Impact score: **{top_player['Impact Score']:.1f}**\n\n"
        "This is an explainable project metric, not an official player rating."
    )


def top_scorers_insight():
    facts = get_match_facts()
    top_scorers = facts["top_scorers"]

    if top_scorers.empty:
        return "No goals were found in the loaded match-event data."

    scorer_lines = []

    for _, player in top_scorers.iterrows():
        scorer_lines.append(
            f"- **{player['Player']}** ({player['Team']}): "
            f"{int(player['Goals'])} goal(s), "
            f"{player['Expected Goals'] if 'Expected Goals' in player else 0}"
        )

    return (
        "**Goalscorers in this match:**\n\n"
        + "\n".join(
            [
                f"- **{player['Player']}** ({player['Team']}): "
                f"{int(player['Goals'])} goal(s), "
                f"{int(player['Shots'])} shot(s), "
                f"impact score {player['Impact Score']:.1f}"
                for _, player in top_scorers.iterrows()
            ]
        )
    )


def possession_insight():
    facts = get_match_facts()
    team_df = facts["team_df"]

    high_possession_team = team_df.loc[team_df["Possession"].idxmax()]
    low_possession_team = team_df.loc[team_df["Possession"].idxmin()]

    xg_difference = (
        high_possession_team["Expected Goals"]
        - low_possession_team["Expected Goals"]
    )

    return (
        f"**{high_possession_team['Team']} had the larger completed-pass "
        f"possession proxy.**\n\n"
        f"They recorded {high_possession_team['Possession']:.1f}% of completed "
        f"passes and completed {int(high_possession_team['Completed Passes'])} passes. "
        f"They created {high_possession_team['Expected Goals']:.2f} xG from "
        f"{int(high_possession_team['Shots'])} shots.\n\n"
        f"{low_possession_team['Team']} recorded "
        f"{low_possession_team['Possession']:.1f}% of the proxy and created "
        f"{low_possession_team['Expected Goals']:.2f} xG from "
        f"{int(low_possession_team['Shots'])} shots.\n\n"
        f"**Interpretation:** the xG difference was {xg_difference:.2f}. "
        f"Possession is a useful context metric, but it does not by itself "
        f"prove that a team created better chances.\n\n"
        f"{format_match_evidence(facts)}"
    )


def attacking_insight():
    facts = get_match_facts()
    team_df = facts["team_df"]

    highest_xg_team = team_df.loc[team_df["Expected Goals"].idxmax()]
    other_team = team_df.loc[team_df["Expected Goals"].idxmin()]

    conversion_rate = (
        100 * highest_xg_team["Goals"] / highest_xg_team["Shots"]
        if highest_xg_team["Shots"] > 0
        else 0
    )

    return (
        f"**{highest_xg_team['Team']} created the stronger attacking output "
        f"by expected goals.**\n\n"
        f"They produced {highest_xg_team['Expected Goals']:.2f} xG from "
        f"{int(highest_xg_team['Shots'])} shots and scored "
        f"{int(highest_xg_team['Goals'])} goal(s). Their goal-per-shot rate "
        f"was {conversion_rate:.1f}%.\n\n"
        f"{other_team['Team']} produced {other_team['Expected Goals']:.2f} xG "
        f"from {int(other_team['Shots'])} shots. Use the shot map to assess "
        f"whether the difference came from shot volume, shot quality, or both.\n\n"
        f"{format_match_evidence(facts)}"
    )


def defensive_insight():
    facts = get_match_facts()
    player_df = facts["player_df"]

    defensive_leader = player_df.sort_values(
        "Defensive Actions",
        ascending=False,
    ).iloc[0]

    return (
        f"**{defensive_leader['Player']} led the match in tracked defensive "
        f"actions.**\n\n"
        f"They recorded {int(defensive_leader['Defensive Actions'])} defensive "
        f"actions for {defensive_leader['Team']}, alongside "
        f"{int(defensive_leader['Goals'])} goal(s), "
        f"{int(defensive_leader['Assists'])} assist(s), and "
        f"{int(defensive_leader['Key Passes'])} key pass(es).\n\n"
        "Tracked defensive actions in this prototype include pressures, "
        "interceptions, clearances, and blocks."
    )


def casual_fan_recap():
    facts = get_match_facts()
    home = facts["home"]
    away = facts["away"]
    top_player = facts["top_player"]

    return (
        f"**Quick recap:** {home['Team']} and {away['Team']} played out a "
        f"{int(home['Goals'])}-{int(away['Goals'])} match. The teams combined "
        f"for {int(home['Shots'] + away['Shots'])} shots and "
        f"{home['Expected Goals'] + away['Expected Goals']:.2f} expected goals. "
        f"The leading prototype impact score belonged to "
        f"**{top_player['Player']}** ({top_player['Impact Score']:.1f}).\n\n"
        f"{format_match_evidence(facts)}"
    )


def help_response():
    facts = get_match_facts()
    metadata = facts["metadata"]

    return (
        f"**I can analyze the loaded match: {metadata['home_team']} vs "
        f"{metadata['away_team']}.**\n\n"
        "Try asking:\n"
        "- Who won and why?\n"
        "- Who was the best player?\n"
        "- Who scored?\n"
        "- Did possession matter?\n"
        "- Which team created better chances?\n"
        "- Who did the most defensive work?\n"
        "- Give me a quick recap.\n\n"
        "Every response is grounded in the calculated event-data metrics "
        "shown in the Analytics page."
    )


def answer_copilot_question(question):
    normalized_question = question.lower().strip()

    if not normalized_question:
        return help_response()

    if any(
        phrase in normalized_question
        for phrase in [
            "help",
            "what can you",
            "what do you",
            "how can you",
            "options",
        ]
    ):
        return help_response()

    if any(
        phrase in normalized_question
        for phrase in [
            "who won",
            "why did",
            "why won",
            "why did the winner",
            "winner",
        ]
    ):
        return why_winner_won()

    if any(
        phrase in normalized_question
        for phrase in [
            "best player",
            "highest impact",
            "most impact",
            "man of the match",
            "top player",
        ]
    ):
        return top_player_insight()

    if any(
        phrase in normalized_question
        for phrase in [
            "who scored",
            "scorer",
            "goalscorer",
            "goal scorer",
        ]
    ):
        return top_scorers_insight()

    if any(
        phrase in normalized_question
        for phrase in [
            "possession",
            "passes",
            "passing",
            "ball",
        ]
    ):
        return possession_insight()

    if any(
        phrase in normalized_question
        for phrase in [
            "attack",
            "attacking",
            "chance",
            "chances",
            "xg",
            "expected goal",
            "shots",
            "shooting",
        ]
    ):
        return attacking_insight()

    if any(
        phrase in normalized_question
        for phrase in [
            "defend",
            "defensive",
            "defender",
            "pressure",
            "interception",
            "clearance",
            "block",
        ]
    ):
        return defensive_insight()

    if any(
        phrase in normalized_question
        for phrase in [
            "recap",
            "summary",
            "summarize",
            "overview",
            "tell me about",
        ]
    ):
        return casual_fan_recap()

    return (
        "I can answer questions about the loaded match using the available "
        "event data, including the result, goalscorers, player impact, "
        "possession proxy, chance creation, and defensive activity.\n\n"
        "Try: **“Who was the best player?”**, **“Who scored?”**, "
        "**“Did possession matter?”**, or **“Which team created better chances?”**"
    )