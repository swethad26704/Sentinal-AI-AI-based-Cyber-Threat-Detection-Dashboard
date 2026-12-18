"""Threat Intelligence: who attacks, who is targeted, how severe."""
from __future__ import annotations

import streamlit as st

from core import threat
from ui import components as comp
from ui.state import go
from ui.theme import html, page_header
from .results import require_result


def render(bundle: dict) -> None:
    res = require_result()
    if res is None:
        return
    s, t = res["summary"], res["table"]

    page_header("Threat Intelligence", "Who is attacking, who is being targeted, and how serious it is.",
                f'<span class="badge badge-warn">Threat level: {s["threat_level"]}</span>')

    c1, c2 = st.columns([1, 1.5], gap="medium")
    with c1:
        html(comp.threat_level_card(s))
    with c2:
        html(comp.severity_card(s))
    st.write("")

    if s["has_ips"]:
        a, b = st.columns(2, gap="medium")
        with a:
            html(comp.ip_table(threat.top_sources(t), "Top Attacking Source IPs", "No attacks were detected."))
        with b:
            html(comp.ip_table(threat.top_targets(t), "Most Targeted Destination IPs", "No attacks were detected."))
    else:
        html('<div class="notice info"><div>This file has no source or destination IP columns, so the attacker and target tables are '
             'skipped. Upload a file with srcip and dstip columns (like the sample files) to see them.</div></div>')
    st.write("")

    p, q = st.columns(2, gap="medium")
    with p:
        html(comp.rate_card(threat.attack_rate_by(t, "proto", 6), "Attacks by Protocol"))
    with q:
        html(comp.rate_card(threat.attack_rate_by(t, "service", 6), "Attacks by Service"))

    st.write("")
    html('<div class="card-title" style="margin-bottom:.5rem">Most Dangerous Records</div>')
    html(comp.danger_table(threat.most_dangerous(t, 10), s["has_ips"]))
    st.write("")
    a, b, _ = st.columns([2, 2, 3])
    a.button("Explain a record", key="th_explain", type="primary", icon=":material/psychology:", on_click=go, args=("explain",))
    b.button("Back to results", key="th_back", icon=":material/arrow_back:", on_click=go, args=("results",))
