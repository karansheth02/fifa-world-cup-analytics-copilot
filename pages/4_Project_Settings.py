import streamlit as st

from src.data_loader import (
    build_match_selector_dataframe,
    download_match_events,
)

st.set_page_config(
    page_title="Project Settings | FIFA Analytics",
    page_icon="⚙️",
    layout="wide",
)

st.title("⚙️ Project Settings")
st.caption("Select any available match from the 2018 FIFA World Cup.")

st.info(
    "Choose a match below and load its event data. The Analytics and AI Copilot "
    "pages will automatically update to use the selected FIFA World Cup match."
)

with st.spinner("Loading 2018 FIFA World Cup match list..."):
    matches_df = build_match_selector_dataframe()

if matches_df.empty:
    st.error(
        "The match list could not be loaded. Confirm that you have an internet "
        "connection, then refresh this page."
    )
    st.stop()

st.success(f"{len(matches_df)} FIFA World Cup 2018 matches are available.")

search_text = st.text_input(
    "Search by country, stage, or date:",
    placeholder="Examples: France, Argentina, Final, Group Stage",
)

filtered_matches = matches_df.copy()

if search_text:
    search_value = search_text.lower()

    filtered_matches = filtered_matches[
        filtered_matches["Label"].str.lower().str.contains(
            search_value,
            na=False,
        )
    ].copy()

if filtered_matches.empty:
    st.warning("No matches match that search. Try a different team or stage.")
    st.stop()

selected_label = st.selectbox(
    "Choose a FIFA World Cup match:",
    filtered_matches["Label"].tolist(),
)

selected_match = filtered_matches.loc[
    filtered_matches["Label"] == selected_label
].iloc[0]

st.subheader("Selected match")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Fixture",
        f"{selected_match['Home Team']} vs {selected_match['Away Team']}",
    )

with col2:
    st.metric("Stage", selected_match["Stage"])

with col3:
    st.metric("Date", selected_match["Date"])

st.caption(f"StatsBomb Match ID: {selected_match['Match ID']}")

if st.button("Load selected match", type="primary"):
    with st.spinner("Downloading match events from StatsBomb Open Data..."):
        try:
            download_match_events(selected_match["Match ID"])

            st.session_state.loaded_match_id = str(selected_match["Match ID"])
            st.session_state.copilot_messages = []

            st.success(
                f"Loaded {selected_match['Home Team']} vs "
                f"{selected_match['Away Team']} successfully. "
                "The Copilot conversation has been reset for the new match."
            )

            st.balloons()

        except Exception as error:
            st.error(
                "The match could not be downloaded. Please check your internet "
                "connection and try again."
            )
            st.exception(error)

st.divider()

st.subheader("How to use the app")

st.markdown(
    """
    1. Search or scroll to find any FIFA World Cup 2018 match.
    2. Select the fixture and click **Load selected match**.
    3. Open **Analytics** to view the KPI cards, timeline, xG shot map, and passing network.
    4. Open **AI Copilot** to ask evidence-grounded questions about that specific match.
    """
)

st.divider()

st.subheader("Data and model notes")

st.markdown(
    """
    - **Data:** StatsBomb Open Data event files.
    - **Coverage:** FIFA World Cup 2018 matches available in the StatsBomb repository.
    - **Possession:** calculated as a completed-pass proxy, not official possession time.
    - **Impact Score:** an explainable project metric, not an official player rating.
    - **Copilot:** responses are based on computed match metrics and are not unrestricted LLM outputs.
    """
)

st.caption(
    "Data source: StatsBomb Open Data. Used for educational and hackathon-prototype analysis."
)