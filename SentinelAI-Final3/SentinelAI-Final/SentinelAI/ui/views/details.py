"""5. Detailed prediction results (search, filter, paginate)"""
from __future__ import annotations

import math

import numpy as np
import streamlit as st

from ui import components as comp
from ui.state import go
from ui.theme import html, page_header
from .results import require_result


def _set_page(n: int) -> None:
    st.session_state.det_page = n


def render(bundle: dict) -> None:
    res = require_result()
    if res is None:
        return
    table, summary = res["table"], res["summary"]
    s = st.session_state

    page_header("Detailed Prediction Results", "Each record is classified as Normal or Attack with a confidence score.")

    if "_blob" not in table.columns:  # one lower-cased text column makes searching instant
        table["_blob"] = (table["source_ip"] + " " + table["destination_ip"] + " " + table["proto"] + " "
                          + table["service"] + " " + table["category"] + " " + table["prediction"]).str.lower()

    f1, f2, f3, f4 = st.columns([3.2, 1.3, 1.8, 1.1], gap="small")
    q = f1.text_input("Search", placeholder="Search records: IP, protocol, service, category", label_visibility="collapsed", key="det_q")
    pred_f = f2.selectbox("Prediction", ["All", "Normal", "Attack"], label_visibility="collapsed", key="det_pred")
    cats = ["All categories"] + list(summary["categories"])
    cat_f = f3.selectbox("Category", cats, label_visibility="collapsed", key="det_cat")
    size = f4.selectbox("Rows per page", [10, 25, 50, 100], label_visibility="collapsed", key="det_size",
                        format_func=lambda n: f"{n} rows")

    sig = (q, pred_f, cat_f, size)
    if s.det_sig != sig:
        s.det_sig, s.det_page = sig, 1

    mask = np.ones(len(table), dtype=bool)
    if pred_f != "All":
        mask &= (table["prediction"] == pred_f).to_numpy()
    if cat_f != "All categories":
        mask &= (table["category"] == cat_f).to_numpy()
    if q.strip():
        mask &= table["_blob"].str.contains(q.strip().lower(), regex=False).to_numpy()
    view = table[mask]

    total = len(view)
    pages = max(1, math.ceil(total / size))
    cur = min(max(s.det_page, 1), pages)
    start = (cur - 1) * size
    chunk = view.iloc[start:start + size]

    html(comp.prediction_table(chunk, summary["has_ips"]))

    shown_from, shown_to = (start + 1, start + len(chunk)) if total else (0, 0)
    info, prev_col, page_col, next_col = st.columns([3, 1.3, 1.3, 1.3], gap="small", vertical_alignment="center")
    info.markdown(f'<div class="pager-info">Showing {shown_from:,} - {shown_to:,} of {total:,} results</div>',
                  unsafe_allow_html=True)
    prev_col.button("‹ Previous", key="pg_prev", disabled=cur <= 1, on_click=_set_page, args=(cur - 1,))
    page_col.markdown(f'<div class="pager-info" style="text-align:center">Page {cur} of {pages:,}</div>',
                      unsafe_allow_html=True)
    next_col.button("Next ›", key="pg_next", type="primary", disabled=cur >= pages, on_click=_set_page, args=(cur + 1,))

    st.write("")
    back_col, _, report_col = st.columns([1.5, 3.5, 1.5], vertical_alignment="center")
    back_col.button("Back to overview", key="back_overview", icon=":material/arrow_back:", on_click=go, args=("results",))
    with report_col:
        html('<div class="right-marker"></div>')
        st.button("View Report", key="view_report", type="primary", icon=":material/description:", on_click=go, args=("reports",))
