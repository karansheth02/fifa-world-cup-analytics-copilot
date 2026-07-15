import streamlit as st

st.set_page_config(
    page_title="FIFA Analytics",
    page_icon="⚽",
    layout="wide"
)

st.title("⚽ FIFA Analytics")
st.subheader("AI-Powered Football Intelligence")

st.write(
    "Explore football data, compare team performance, identify player impact, "
    "and generate clear AI-powered match insights."
)

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Primary Focus", "Match Analytics")

with col2:
    st.metric("Data Source", "Demo Data")

with col3:
    st.metric("Status", "Foundation Ready")

st.info(
    "This app is being designed as a configurable hackathon project. "
    "The analytics modules and AI workflow can be adapted when the official "
    "challenge is announced."
)