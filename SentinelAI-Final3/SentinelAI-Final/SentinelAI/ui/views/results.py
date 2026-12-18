"""4. Results overview"""
from __future__ import annotations

from html import escape

import streamlit as st

from ui import components as comp
from ui.state import go
from ui.theme import empty_state, html, page_header


def require_result() -> dict | None:
    """Shared guard for views that need an analysis. Shows a friendly empty state if there is none."""
    res = st.session_state.result
    if res is None:
        page_header("No results yet", "Run a detection to see the analysis here.")
        empty_state("Nothing to show yet", "Upload a network traffic CSV and run the detection first.")
        st.write("")
        st.button("Upload a file", key="empty_upload", type="primary", icon=":material/upload:", on_click=go, args=("upload",))
    return res


def render(bundle: dict) -> None:
    res = require_result()
    if res is None:
        return
    s, metrics = res["summary"], bundle["metrics"]

    badge = '<span class="badge badge-ok">Analysis Complete</span>'
    page_header("Detection Results", "Here's the summary of your network traffic analysis.", badge)
    html(f'<p class="card-sub" style="margin:-.6rem 0 1rem">{escape(s["file_name"])} &nbsp;|&nbsp; analysed {s["analysed_at"]} in {s["seconds"]} s</p>')

    html(comp.kpi_row(s))
    st.write("")
    c1, c2 = st.columns(2, gap="medium")
    with c1:
        html(comp.donut_card(s))
    with c2:
        html(comp.bars_card(s))
    st.write("")
    c3, c4 = st.columns([1, 1.15], gap="medium")
    with c3:
        html(comp.category_card(s))
    with c4:
        html(comp.insights_card(s, metrics))

    st.write("")
    a, b, c, _ = st.columns([2.3, 1.9, 1.9, 1.5])
    a.button("View detailed predictions", key="to_details", type="primary", icon=":material/table_rows:", on_click=go, args=("details",))
    b.button("Threat intelligence", key="to_threats", icon=":material/security:", on_click=go, args=("threats",))
    c.button("Download reports", key="to_reports", icon=":material/description:", on_click=go, args=("reports",))
