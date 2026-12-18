"""Left navigation rail."""
from __future__ import annotations

import streamlit as st

from .icons import logo
from .state import go
from .theme import html

NAV = [
    ("home", "Home", ":material/home:"),
    ("upload", "Upload & Detect", ":material/upload:"),
    ("results", "Results", ":material/bar_chart:"),
    ("threats", "Threat Intel", ":material/security:"),
    ("explain", "Explain & Test", ":material/psychology:"),
    ("reports", "Reports", ":material/description:"),
    ("about", "About", ":material/info:"),
]
# views that belong to a nav item without having their own entry
ALIAS = {"processing": "upload", "details": "results"}


def render() -> None:
    active = ALIAS.get(st.session_state.page, st.session_state.page)
    with st.sidebar:
        html(f'<div class="brand">{logo(30, "sb-logo")}<span>SentinelAI</span></div>')
        for key, label, icon in NAV:
            st.button(label, key=f"nav_{key}", icon=icon, type="primary" if key == active else "secondary",
                      on_click=go, args=(key,))
        html(f'''<div class="side-card">{logo(34, "sc-logo")}
        <div><b>AI-Powered<br>Cyber Security</b><span>Detect. Analyze. Protect.</span></div></div>''')
