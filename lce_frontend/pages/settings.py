import streamlit as st

from lce_frontend.utils import APIClient


def render():
    st.header("Settings")

    st.subheader("API Connection")
    api_url = st.text_input(
        "API URL",
        value=st.session_state.get("api_url", "http://localhost:8000"),
        help="URL of the FastAPI backend",
    )
    st.session_state.api_url = api_url

    # Test connection
    client = APIClient(api_url)
    if st.button("Test Connection"):
        if client.health_check():
            st.success("Connected to API successfully")
        else:
            st.error(f"Cannot connect to API at {api_url}")

    st.markdown("---")

    st.subheader("Claude AI Integration (Optional)")
    st.info(
        "Provide your Anthropic API key to enable AI-powered text enhancement. "
        "Your key is stored only in this browser session and is never saved to disk."
    )

    api_key = st.text_input(
        "Anthropic API Key",
        type="password",
        value=st.session_state.get("anthropic_api_key", ""),
        help="Starts with 'sk-ant-'. Only sent to Anthropic's API for text enhancement.",
    )
    st.session_state.anthropic_api_key = api_key

    if api_key:
        st.success("API key configured for this session")
    else:
        st.warning("No API key set. Claude enhancement features will be unavailable.")
