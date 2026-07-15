# FIFA World Cup Analytics Copilot

An interactive Streamlit application for exploring FIFA World Cup 2018 match-event data.

## Features

- Browse and load any available 2018 FIFA World Cup match
- Match KPI cards: score, expected goals, shots, and completed-pass possession proxy
- Key-event timeline for goals, cards, and substitutions
- Team-comparison chart
- Explainable player-impact score
- Interactive xG shot map
- Passing network with adjustable connection threshold
- Evidence-grounded AI Copilot for questions about the selected match
- Automatic Copilot reset when a new match is loaded

## How the Copilot works

The Copilot does not invent match statistics.

1. The app loads a StatsBomb event-data JSON file.
2. Python calculates the metrics used by the dashboard.
3. The Copilot answers common football analytics questions using only those calculated metrics.
4. The player impact score is a transparent prototype metric, not an official player rating.

## Run locally

```bash
python -m venv .venv
source .venv/Scripts/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the local address shown in the terminal, usually:

```text
http://localhost:8501
```

## Project structure

```text
fifaanalylitics/
├── app.py
├── requirements.txt
├── README.md
├── pages/
│   ├── 2_Analytics.py
│   ├── 3_AI_Copilot.py
│   └── 4_Project_Settings.py
├── src/
│   ├── charts.py
│   ├── data_loader.py
│   └── insights.py
└── data/raw/
    └── statsbomb_match_events.json
```

## Data source

This project uses StatsBomb Open Data for educational and hackathon-prototype analysis.

StatsBomb Open Data repository:  
https://github.com/statsbomb/open-data

## Limitations

- Possession is estimated using a completed-pass proxy; it is not official possession time.
- The player impact score is a custom, explainable prototype calculation.
- The Copilot is rule-based and evidence-grounded; it is structured to support a future LLM integration without allowing unsupported statistical claims.



run the app
python -m streamlit run app.py

