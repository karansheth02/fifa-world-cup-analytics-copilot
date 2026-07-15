import json
from pathlib import Path

import pandas as pd
import requests


RAW_DATA_DIR = Path("data/raw")
RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)

RAW_EVENTS_PATH = RAW_DATA_DIR / "statsbomb_match_events.json"
WORLD_CUP_MATCHES_PATH = RAW_DATA_DIR / "world_cup_2018_matches.json"

STATSBOMB_RAW_BASE_URL = (
    "https://raw.githubusercontent.com/statsbomb/open-data/master/data"
)

WORLD_CUP_COMPETITION_ID = 43
WORLD_CUP_SEASON_ID = 3


def load_demo_team_metrics():
    return pd.DataFrame(
        {
            "Team": ["France", "Argentina"],
            "Goals": [4, 3],
            "Shots": [13, 11],
            "Shots on Target": [5, 4],
            "Expected Goals": [1.80, 1.45],
            "Pass Accuracy": [82.0, 84.0],
            "Possession": [45.0, 55.0],
            "Completed Passes": [365, 445],
        }
    )


def load_demo_player_metrics():
    return pd.DataFrame(
        {
            "Player": [
                "Kylian Mbappé",
                "Antoine Griezmann",
                "Lionel Messi",
                "Ángel Di María",
                "Benjamin Pavard",
                "N'Golo Kanté",
            ],
            "Team": [
                "France",
                "France",
                "Argentina",
                "Argentina",
                "France",
                "France",
            ],
            "Goals": [2, 1, 0, 1, 1, 0],
            "Assists": [0, 1, 2, 0, 0, 0],
            "Key Passes": [2, 3, 4, 2, 1, 1],
            "Shots": [4, 2, 3, 3, 1, 0],
            "Defensive Actions": [1, 2, 1, 1, 3, 10],
        }
    )


def add_impact_score(player_df):
    df = player_df.copy()

    df["Impact Score"] = (
        3 * df["Goals"]
        + 2 * df["Assists"]
        + 0.8 * df["Key Passes"]
        + 0.5 * df["Shots"]
        + 0.3 * df["Defensive Actions"]
    ).round(1)

    return df.sort_values("Impact Score", ascending=False)


def download_world_cup_matches():
    url = (
        f"{STATSBOMB_RAW_BASE_URL}/matches/"
        f"{WORLD_CUP_COMPETITION_ID}/{WORLD_CUP_SEASON_ID}.json"
    )

    response = requests.get(url, timeout=30)
    response.raise_for_status()

    WORLD_CUP_MATCHES_PATH.write_bytes(response.content)

    return response.json()


def load_world_cup_matches():
    if not WORLD_CUP_MATCHES_PATH.exists():
        try:
            return download_world_cup_matches()
        except requests.RequestException:
            return []

    with open(WORLD_CUP_MATCHES_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


def build_match_selector_dataframe():
    matches = load_world_cup_matches()
    records = []

    for match in matches:
        home_team = match.get("home_team", {}).get("home_team_name", "Home Team")
        away_team = match.get("away_team", {}).get("away_team_name", "Away Team")
        stage = match.get("competition_stage", {}).get("name", "Unknown Stage")
        match_date = match.get("match_date", "Unknown Date")
        match_id = match.get("match_id")

        records.append(
            {
                "Match ID": match_id,
                "Home Team": home_team,
                "Away Team": away_team,
                "Stage": stage,
                "Date": match_date,
                "Label": (
                    f"{home_team} vs {away_team} | "
                    f"{stage} | {match_date}"
                ),
            }
        )

    match_df = pd.DataFrame(records)

    if match_df.empty:
        return match_df

    stage_order = {
        "Final": 1,
        "3rd Place Final": 2,
        "Semi-finals": 3,
        "Quarter-finals": 4,
        "Round of 16": 5,
        "Group Stage": 6,
    }

    match_df["Stage Order"] = match_df["Stage"].map(stage_order).fillna(99)

    return match_df.sort_values(
        ["Stage Order", "Date", "Home Team"],
        ascending=[True, True, True],
    ).reset_index(drop=True)


def download_match_events(match_id):
    url = f"{STATSBOMB_RAW_BASE_URL}/events/{match_id}.json"

    response = requests.get(url, timeout=45)
    response.raise_for_status()

    RAW_EVENTS_PATH.write_bytes(response.content)

    return response.json()


def load_statsbomb_events():
    if not RAW_EVENTS_PATH.exists():
        return []

    with open(RAW_EVENTS_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


def get_match_metadata(events):
    if not events:
        return {
            "home_team": "France",
            "away_team": "Argentina",
            "match_name": "FIFA World Cup 2018",
        }

    teams = []

    for event in events:
        team_name = event.get("team", {}).get("name")

        if team_name and team_name not in teams:
            teams.append(team_name)

        if len(teams) == 2:
            break

    return {
        "home_team": teams[0] if len(teams) > 0 else "Home Team",
        "away_team": teams[1] if len(teams) > 1 else "Away Team",
        "match_name": "FIFA World Cup 2018",
    }


def build_real_team_metrics():
    events = load_statsbomb_events()

    if not events:
        return load_demo_team_metrics()

    metadata = get_match_metadata(events)
    teams = [metadata["home_team"], metadata["away_team"]]

    records = []

    for team in teams:
        team_events = [
            event
            for event in events
            if event.get("team", {}).get("name") == team
        ]

        shots = [
            event
            for event in team_events
            if event.get("type", {}).get("name") == "Shot"
        ]

        passes = [
            event
            for event in team_events
            if event.get("type", {}).get("name") == "Pass"
        ]

        completed_passes = [
            event
            for event in passes
            if "outcome" not in event.get("pass", {})
        ]

        goals = [
            shot
            for shot in shots
            if shot.get("shot", {}).get("outcome", {}).get("name") == "Goal"
        ]

        shots_on_target = [
            shot
            for shot in shots
            if shot.get("shot", {}).get("outcome", {}).get("name")
            in ["Goal", "Saved", "Saved To Post"]
        ]

        expected_goals = sum(
            shot.get("shot", {}).get("statsbomb_xg", 0)
            for shot in shots
        )

        pass_accuracy = (
            round(100 * len(completed_passes) / len(passes), 1)
            if passes
            else 0
        )

        records.append(
            {
                "Team": team,
                "Goals": len(goals),
                "Shots": len(shots),
                "Shots on Target": len(shots_on_target),
                "Expected Goals": round(expected_goals, 2),
                "Pass Accuracy": pass_accuracy,
                "Possession": 0.0,
                "Completed Passes": len(completed_passes),
            }
        )

    result = pd.DataFrame(records)

    total_completed_passes = result["Completed Passes"].sum()

    if total_completed_passes > 0:
        result["Possession"] = (
            100 * result["Completed Passes"] / total_completed_passes
        ).round(1)

    return result


def build_real_player_metrics():
    events = load_statsbomb_events()

    if not events:
        return add_impact_score(load_demo_player_metrics())

    records = {}

    for event in events:
        player_name = event.get("player", {}).get("name")
        team_name = event.get("team", {}).get("name")

        if not player_name or not team_name:
            continue

        if player_name not in records:
            records[player_name] = {
                "Player": player_name,
                "Team": team_name,
                "Goals": 0,
                "Assists": 0,
                "Key Passes": 0,
                "Shots": 0,
                "Defensive Actions": 0,
            }

        event_type = event.get("type", {}).get("name")

        if event_type == "Shot":
            records[player_name]["Shots"] += 1

            outcome = event.get("shot", {}).get("outcome", {}).get("name")

            if outcome == "Goal":
                records[player_name]["Goals"] += 1

        elif event_type == "Pass":
            pass_data = event.get("pass", {})

            if pass_data.get("goal_assist"):
                records[player_name]["Assists"] += 1

            if pass_data.get("shot_assist"):
                records[player_name]["Key Passes"] += 1

        elif event_type in ["Interception", "Clearance", "Block", "Pressure"]:
            records[player_name]["Defensive Actions"] += 1

    result = pd.DataFrame(records.values())

    if result.empty:
        return add_impact_score(load_demo_player_metrics())

    return add_impact_score(result)