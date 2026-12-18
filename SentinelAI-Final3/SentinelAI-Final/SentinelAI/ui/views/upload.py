"""2. Upload & Detect"""
from __future__ import annotations

import io
from html import escape

import pandas as pd
import streamlit as st

from core import config as C
from core.preprocessing import DataValidationError, prepare_features
from core.synthetic import ensure_sample_file
from ui.icons import icon
from ui.state import reset_upload, start_analysis
from ui.theme import html, notice, page_header


def _inspect(data: bytes) -> dict:
    """Cheap look at an upload (header + 5 rows) without parsing the whole file."""
    try:
        head = pd.read_csv(io.BytesIO(data), nrows=5, low_memory=False)
    except pd.errors.EmptyDataError:
        raise DataValidationError("The file is empty. Upload a CSV that contains network traffic records.")
    except (pd.errors.ParserError, UnicodeDecodeError):
        raise DataValidationError("The file could not be read as a CSV. Save it as plain comma-separated text and try again.")
    rows = data.count(b"\n") - (1 if data.endswith(b"\n") else 0)
    _, missing = prepare_features(head)
    cols = [str(c).strip().lower() for c in head.columns]
    return {"head": head, "rows": max(rows, 0), "cols": len(head.columns), "found": len(C.FEATURES) - len(missing),
            "has_labels": C.LABEL_COL in cols, "has_ips": any(c in cols for c in C.SRC_IP_COLS)}


def render(bundle: dict) -> None:
    page_header("Upload Network Traffic Data",
                "Upload a CSV file containing network traffic records. The model will analyze and classify each record as Normal or Attack.")

    s = st.session_state
    uploaded = st.file_uploader("Network traffic CSV", type=["csv"], key=f"uploader_{s.uploader_nonce}", label_visibility="collapsed")
    html(f'<p class="card-sub" style="text-align:center;margin:.5rem 0 1rem">Supported format: CSV (maximum {C.MAX_UPLOAD_MB}MB)</p>')

    if uploaded is not None:
        _file_panel(uploaded.name, uploaded.getvalue())

    # ------------------------------------------------------------ sample file card (download only)
    sample = ensure_sample_file()
    info_col, btn = st.columns([4.4, 1.3], gap="medium", vertical_alignment="center")
    with info_col:
        html(f'''<div class="card"><div class="sample"><div class="file-ic">{icon("database", 22)}</div>
        <div><span>Sample File</span><b>{escape(sample.name)}</b></div></div></div>''')
    btn.download_button("Download sample", data=sample.read_bytes(), file_name=sample.name, mime="text/csv",
                        key="dl_sample", icon=":material/download:")


def _file_panel(name: str, data: bytes) -> None:
    """File summary + Run / Remove buttons. Never lets an error escape as a stack trace."""
    try:
        info = _inspect(data)
    except DataValidationError as exc:
        notice("error", str(exc))
        st.button("Remove file", key="rm_bad", on_click=reset_upload)
        return
    except Exception:
        notice("error", "This file could not be read. Make sure it is a valid CSV and try again.")
        st.button("Remove file", key="rm_bad", on_click=reset_upload)
        return

    ok = info["found"] >= len(C.FEATURES) * 0.9
    pills = (f'<span class="pill {"ok" if ok else "warn"}">{info["found"]} of {len(C.FEATURES)} features found</span>'
             f'<span class="pill">{info["cols"]} columns</span>'
             + ('<span class="pill ok">Labels found: accuracy will be verified</span>' if info["has_labels"] else "")
             + ('<span class="pill ok">IP addresses found</span>' if info["has_ips"] else ""))
    html(f'''<div class="card"><div class="ready"><div class="file-ic">{icon("report", 24)}</div>
    <div class="meta"><b>{escape(name)}</b><span>{info["rows"]:,} records &nbsp;|&nbsp; {len(data) / 1e6:.2f} MB</span></div></div>
    <div class="pills">{pills}</div></div>''')
    if not ok:
        notice("info", "Some feature columns are missing. They will be filled with training-set medians, which can lower accuracy.")
    a, b, _ = st.columns([1.3, 1.1, 4])
    a.button("Run Detection", key="run", type="primary", icon=":material/play_arrow:", on_click=start_analysis, args=(name, data))
    b.button("Remove file", key="rm", on_click=reset_upload)
    st.write("")
