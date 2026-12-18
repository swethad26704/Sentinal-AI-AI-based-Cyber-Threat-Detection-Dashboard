"""Session state defaults and navigation callbacks."""
from __future__ import annotations

import streamlit as st

DEFAULTS = {
    "page": "home",
    "input": None,          # {"name": str, "bytes": bytes} waiting to be analysed
    "result": None,         # {"table": DataFrame, "summary": dict}
    "uploader_nonce": 0,
    "det_page": 1,
    "det_sig": None,
    "csv_bytes": None,
    "pdf_bytes": None,
    "sr_result": None,      # last single-record check
    "explain_for": None,    # which analysis the record picker was initialised for
}


def init() -> None:
    for key, value in DEFAULTS.items():
        st.session_state.setdefault(key, value)


def go(page: str) -> None:
    """Button callback: switch the visible view."""
    st.session_state.page = page


def start_analysis(name: str, data: bytes) -> None:
    """Button callback: queue a file and jump to the processing view."""
    s = st.session_state
    s.input = {"name": name, "bytes": data}
    s.result, s.csv_bytes, s.pdf_bytes, s.det_sig, s.det_page = None, None, None, None, 1
    s.page = "processing"


def reset_upload() -> None:
    """Clear the chosen file by giving the uploader a brand-new key."""
    st.session_state.uploader_nonce = st.session_state.get("uploader_nonce", 0) + 1
    st.session_state.input = None
