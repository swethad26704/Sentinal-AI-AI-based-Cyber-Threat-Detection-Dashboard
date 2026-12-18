"""3. Processing"""
from __future__ import annotations

import time

import streamlit as st

from core.inference import run_detection
from core.preprocessing import DataValidationError, read_csv_bytes
from ui.icons import icon
from ui.state import go, reset_upload
from ui.theme import clean, notice, page_header

STEPS = ["Reading the file...", "Preprocessing data...", "Making predictions...", "Generating results..."]


def _panel(step: int, pct: int) -> str:
    rows = ""
    for i, label in enumerate(STEPS):
        state = "done" if (i < step or pct >= 100) else "active" if i == step else ""
        dot = icon("check", 12, 3) if state == "done" else ""
        rows += f'<div class="pstep {state}"><span class="dot">{dot}</span>{label}</div>'
    return clean(f'''<div class="proc"><div class="spinner"></div><div class="proc-card">{rows}
    <div class="pbar"><i style="width:{pct}%"></i></div><div class="ptext">Processing {pct}%</div></div>
    <p class="card-sub" style="margin-top:1rem">This may take a few moments depending on the file size.</p></div>''')


def render(bundle: dict) -> None:
    s = st.session_state
    job = s.input
    if not job:
        s.page = "upload"
        st.rerun()

    page_header("Processing Your File", "Please wait while we analyze the data using our trained Random Forest model.")
    slot = st.empty()

    last = {"step": -1}

    def draw(step: int, pct: int) -> None:
        slot.markdown(_panel(step, pct), unsafe_allow_html=True)
        if step != last["step"]:      # short pause on each new stage so small files still show the progress
            last["step"] = step
            time.sleep(0.35)

    try:
        draw(0, 5)
        raw = read_csv_bytes(job["bytes"])
        draw(0, 14)
        result = run_detection(raw, bundle, job["name"], progress=draw)
    except DataValidationError as exc:
        slot.empty()
        notice("error", str(exc))
        _recover()
        return
    except Exception as exc:  # unexpected: show it instead of a stack trace
        slot.empty()
        notice("error", f"Something went wrong while analysing the file ({type(exc).__name__}: {exc}).")
        _recover()
        return

    s.result, s.input = result, None
    time.sleep(0.5)
    s.page = "results"
    st.rerun()


def _recover() -> None:
    st.session_state.input = None
    st.button("Back to upload", key="proc_back", type="primary", on_click=go, args=("upload",))
    st.button("Remove file", key="proc_reset", on_click=reset_upload)
