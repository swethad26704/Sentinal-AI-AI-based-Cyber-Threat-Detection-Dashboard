"""6. Reports & Export"""
from __future__ import annotations

import time

import streamlit as st

from core import reports as R
from ui.icons import icon
from ui.theme import html, page_header
from .results import require_result


def render(bundle: dict) -> None:
    res = require_result()
    if res is None:
        return
    s, m, st_ = res["summary"], bundle["metrics"], st.session_state

    page_header("Reports & Export", "Download your analysis results and reports.")

    if st_.csv_bytes is None or st_.pdf_bytes is None:
        with st.spinner("Preparing your downloads..."):
            st_.csv_bytes = R.predictions_csv(res["table"])
            st_.pdf_bytes = R.build_pdf(s, m)

    stamp = time.strftime("%Y%m%d_%H%M")
    c1, c2 = st.columns(2, gap="large")
    with c1:
        html(f'''<div class="rc-marker rc-blue"></div><div class="rc rc-blue"><div class="ic">{icon("report", 28)}</div>
        <b>Prediction Results</b><span>Download the complete prediction results as a CSV file.</span></div>''')
        st.download_button("Download CSV", data=st_.csv_bytes, file_name=f"sentinelai_predictions_{stamp}.csv", mime="text/csv",
                           key="dl_csv", icon=":material/download:")
    with c2:
        html(f'''<div class="rc-marker rc-green"></div><div class="rc rc-green"><div class="ic">{icon("report", 28)}</div>
        <b>Analysis Report</b><span>Get a detailed summary report with key insights and statistics.</span></div>''')
        st.download_button("Download Report", data=st_.pdf_bytes, file_name=f"sentinelai_report_{stamp}.pdf", mime="application/pdf",
                           key="dl_pdf", icon=":material/download:")

    acc = f'{m["accuracy"] * 100:.2f}%'
    rows = [("Total Records", f'{s["total"]:,}'), ("Normal Traffic", f'{s["normal"]:,} ({s["normal_pct"]}%)'),
            ("Detected Attacks", f'{s["attacks"]:,} ({s["attack_pct"]}%)'), ("Attack Percentage", f'{s["attack_pct"]}%'),
            ("Model", "Random Forest"), ("Dataset", m["source"]), ("Accuracy", acc)]
    kv = "".join(f"<dt>{k}</dt><dd>{v}</dd>" for k, v in rows)
    st.write("")
    html(f'''<div class="card"><div class="card-title">Report Preview</div>
    <p style="font-weight:600;margin:0 0 1rem">SentinelAI - Cyber Threat Detection Report</p><dl class="kv">{kv}</dl></div>''')
