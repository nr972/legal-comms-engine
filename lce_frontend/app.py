import streamlit as st

st.set_page_config(
    page_title="Legal Communications Engine",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Initialize session state
if "api_url" not in st.session_state:
    st.session_state.api_url = "http://localhost:8000"
if "anthropic_api_key" not in st.session_state:
    st.session_state.anthropic_api_key = ""

# Page navigation
pages = {
    "Generate Communication": "lce_frontend/pages/generate.py",
    "Communication Log": "lce_frontend/pages/log.py",
    "Settings": "lce_frontend/pages/settings.py",
}

st.sidebar.title("Legal Comms Engine")
st.sidebar.markdown("---")
selection = st.sidebar.radio("Navigate", list(pages.keys()))

# Import and run the selected page
if selection == "Generate Communication":
    from lce_frontend.pages.generate import render
    render()
elif selection == "Communication Log":
    from lce_frontend.pages.log import render
    render()
elif selection == "Settings":
    from lce_frontend.pages.settings import render
    render()
