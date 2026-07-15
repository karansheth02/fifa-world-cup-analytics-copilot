import streamlit as st

from src.insights import (
    answer_copilot_question,
    get_match_context,
    help_response,
    match_summary,
)

st.set_page_config(
    page_title="AI Copilot | FIFA Analytics",
    page_icon="🤖",
    layout="wide",
)

events, metadata, _, _ = get_match_context()

current_match_key = f"{metadata['home_team']}_vs_{metadata['away_team']}"

st.title("🤖 FIFA World Cup Analytics Copilot")
st.caption(
    f"Ask questions about {metadata['home_team']} vs {metadata['away_team']} "
    "using grounded match-event data."
)

if not events:
    st.warning(
        "Real event data was not found, so the app is using fallback demo data. "
        "Add statsbomb_match_events.json to data/raw/."
    )

st.info(
    "Evidence-first copilot: it calculates match metrics from the local "
    "StatsBomb event file, then explains only those computed results. "
    "It does not invent statistics."
)

if (
    "copilot_match_key" not in st.session_state
    or st.session_state.copilot_match_key != current_match_key
):
    st.session_state.copilot_match_key = current_match_key
    st.session_state.copilot_messages = [
        {
            "role": "assistant",
            "content": (
                f"Hi! I am ready to analyze **{metadata['home_team']} vs "
                f"{metadata['away_team']}**.\n\n{match_summary()}"
            ),
        }
    ]

if "copilot_messages" not in st.session_state:
    st.session_state.copilot_messages = [
        {
            "role": "assistant",
            "content": help_response(),
        }
    ]

top_left, top_right = st.columns([5, 1])

with top_left:
    st.subheader("Chat with the match data")

with top_right:
    if st.button("Clear chat", use_container_width=True):
        st.session_state.copilot_messages = [
            {
                "role": "assistant",
                "content": help_response(),
            }
        ]
        st.rerun()

for message in st.session_state.copilot_messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

st.subheader("Suggested questions")

suggestion_col1, suggestion_col2, suggestion_col3, suggestion_col4 = st.columns(4)

with suggestion_col1:
    ask_winner = st.button("Why did the winner win?", use_container_width=True)

with suggestion_col2:
    ask_player = st.button("Who was the best player?", use_container_width=True)

with suggestion_col3:
    ask_chances = st.button(
        "Which team created better chances?",
        use_container_width=True,
    )

with suggestion_col4:
    ask_recap = st.button("Give me a fan recap", use_container_width=True)

selected_question = None

if ask_winner:
    selected_question = "Why did the winning team win?"
elif ask_player:
    selected_question = "Who was the best player?"
elif ask_chances:
    selected_question = "Which team created better chances?"
elif ask_recap:
    selected_question = "Give me a quick recap"

user_question = st.chat_input(
    "Ask about goals, players, xG, possession, passing, defense, or the match story..."
)

if user_question:
    selected_question = user_question

if selected_question:
    st.session_state.copilot_messages.append(
        {
            "role": "user",
            "content": selected_question,
        }
    )

    with st.chat_message("user"):
        st.markdown(selected_question)

    with st.chat_message("assistant"):
        with st.spinner("Analyzing match events..."):
            answer = answer_copilot_question(selected_question)
            st.markdown(answer)

    st.session_state.copilot_messages.append(
        {
            "role": "assistant",
            "content": answer,
        }
    )

st.divider()

with st.expander("Copilot capabilities and limitations"):
    st.markdown(
        """
        **What it can answer**
        - Final score, summary, and match story
        - Why the winning team won
        - Goalscorers and leading player-impact score
        - xG, shots, chance creation, and finishing context
        - Completed-pass possession proxy
        - Defensive-action leaders

        **How it stays grounded**
        - It uses the same locally loaded StatsBomb event data as the dashboard.
        - Python calculates the statistics before any narrative is generated.
        - The player impact score is a transparent prototype metric.
        - It will say when a question is outside the available match data.

        **LLM-ready design**
        - This interface can later call Gemini or another model.
        - A future model should receive only structured computed facts,
          preserving the evidence-first approach.
        """
    )

st.caption(
    "Data source: StatsBomb Open Data. This prototype is designed for "
    "educational and hackathon analysis."
)