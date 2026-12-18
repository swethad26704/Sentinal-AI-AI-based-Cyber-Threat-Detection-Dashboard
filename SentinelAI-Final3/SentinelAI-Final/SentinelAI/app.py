"""SentinelAI - AI-based cyber threat detection dashboard.

Run with:  streamlit run app.py
"""
import streamlit as st

st.set_page_config(page_title="SentinelAI", page_icon="🛡️", layout="wide", initial_sidebar_state="expanded")

from core import model  # noqa: E402
from ui import sidebar, state, theme  # noqa: E402
from ui.views import about, details, explain, home, processing, reports, results, threats, upload  # noqa: E402

VIEWS = {
    "home": home, "upload": upload, "processing": processing, "results": results,
    "details": details, "reports": reports, "about": about, "threats": threats, "explain": explain
}
@st.cache_resource(show_spinner="Preparing the detection engine. The first launch trains the model (about 20 seconds)...")
def load_engine() -> dict:
    return model.ensure_model()


def main() -> None:
    state.init()
    theme.inject()
    bundle = load_engine()
    sidebar.render()
    theme.topbar()
    VIEWS[st.session_state.page].render(bundle)


main()
