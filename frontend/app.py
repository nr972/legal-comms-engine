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
    "Generate Communication": "frontend/pages/generate.py",
    "Communication Log": "frontend/pages/log.py",
    "Settings": "frontend/pages/settings.py",
}

st.sidebar.title("Legal Comms Engine")
st.sidebar.markdown("---")
selection = st.sidebar.radio("Navigate", list(pages.keys()))

# Import and run the selected page
if selection == "Generate Communication":
    from frontend.pages.generate import render
    render()
elif selection == "Communication Log":
    from frontend.pages.log import render
    render()
elif selection == "Settings":
    from frontend.pages.settings import render
    render()
