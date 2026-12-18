"""Explain & Test: why a record was flagged, and a single-record checker."""
from __future__ import annotations

from html import escape

import streamlit as st

from core import explain, threat
from core.presets import FIELDS, OPTIONS, PRESETS
from core.risk import FEATURE_LABELS
from ui import components as comp
from ui.state import go
from ui.theme import empty_state, html, page_header


def render(bundle: dict) -> None:
    page_header("Explain & Test", "See exactly why the model made a decision, or test a single connection yourself.")
    tab_a, tab_b = st.tabs(["Explain a record", "Single-record checker"])
    with tab_a:
        _record_tab(bundle)
    with tab_b:
        _checker_tab(bundle)

    st.write("")
    st.button("View Reports", key="explain_view_reports", type="secondary", icon=":material/description:", on_click=go, args=("reports",))


# ---------------------------------------------------------------- shared pieces
def _verdict(prob: float, attack: bool, details: list[tuple[str, str]], headline: str) -> None:
    dl = "".join(f"<dt>{escape(k)}</dt><dd>{v}</dd>" for k, v in details)
    html(f'''<div class="card"><div class="verdict"><div>{comp.gauge(prob)}</div><div><dl>{dl}</dl></div></div>
    <div class="headline">{escape(headline)}</div></div>''')


def _bars_card(rows: list[dict], bias: float, typical_label: str) -> None:
    html(f'''<div class="card"><div class="card-title">What drove this decision</div>
    <p class="card-sub" style="margin:-.4rem 0 1rem">Each bar shows how many percentage points a feature added to (right) or removed from (left)
    the attack probability. The starting point is {bias * 100:.0f}%, an average record from the training data.</p>
    {comp.contribution_bars(rows, typical_label)}</div>''')


def _verdict_tag(attack: bool) -> str:
    return f'<span class="tag tag-{"attack" if attack else "normal"}">{"Attack" if attack else "Normal"}</span>'


# ---------------------------------------------------------------- tab 1: explain a record from the analysis
def _record_tab(bundle: dict) -> None:
    s = st.session_state
    res = s.result
    if res is None:
        empty_state("No analysis to explain yet", "Run a detection first, then come back to inspect any single record.", "search")
        st.write("")
        st.button("Upload a file", key="ex_upload", type="primary", icon=":material/upload:", on_click=go, args=("upload",))
        return

    t, X, summ = res["table"], res["features"], res["summary"]
    token = f'{summ["analysed_at"]}|{summ["file_name"]}|{summ["total"]}'
    if s.explain_for != token:  # new analysis: start on its most dangerous record
        top = threat.most_dangerous(t, 1)
        s["explain_rec"] = int(top["id"].iloc[0]) if len(top) else 1
        s.explain_for = token

    c1, c2 = st.columns([1, 3], vertical_alignment="bottom")
    rec = int(c1.number_input("Record number", min_value=1, max_value=len(t), step=1, key="explain_rec"))
    c2.markdown('<p class="card-sub" style="margin:0 0 .5rem">Starts on the most dangerous record. Enter any record number from the results table.</p>',
                unsafe_allow_html=True)

    row, xrow = t.iloc[rec - 1], X.iloc[[rec - 1]]
    if "typical" not in res:
        res["typical"] = explain.typical_values(X, (t["prediction"] == "Normal").to_numpy())
    bias, contrib, prob = explain.contributions(bundle["binary"], xrow)
    rows = explain.explain_rows(contrib, xrow.iloc[0], res["typical"])
    attack = row["prediction"] == "Attack"

    traffic = (f'{escape(str(row["source_ip"]))} to {escape(str(row["destination_ip"]))}' if summ["has_ips"]
               else f'{escape(str(row["proto"]))} / {escape(str(row["service"]))}')
    details = [("Record", f"#{rec:,}"), ("Traffic", traffic), ("Verdict", _verdict_tag(attack)),
               ("Confidence", f'{row["confidence"]:.2f}%'), ("Attack type", escape(str(row["category"])) if attack else "-"),
               ("Severity", comp.sev_tag(row["severity"]))]
    _verdict(prob, attack, details, explain.headline(rows, attack=attack))
    st.write("")
    _bars_card(rows, bias, "typical normal")


# ---------------------------------------------------------------- tab 2: single-record checker
def _apply_preset() -> None:
    p = PRESETS[st.session_state.sr_preset]
    for f in FIELDS:
        st.session_state[f"sr_{f}"] = p[f]


def _checker_tab(bundle: dict) -> None:
    s = st.session_state
    if "sr_preset" not in s:
        s["sr_preset"] = next(iter(PRESETS))
        _apply_preset()

    st.markdown('<p class="card-sub">Describe one network connection and the model will classify it. Packet sizes, rates and loads are '
                'calculated for you; all other features use typical training values.</p>', unsafe_allow_html=True)
    st.selectbox("Load an example", list(PRESETS), key="sr_preset", on_change=_apply_preset)

    a = st.columns(3)
    for col, f in zip(a, ("proto", "service", "state")):
        col.selectbox(FEATURE_LABELS[f], OPTIONS[f], key=f"sr_{f}")
    b = st.columns(4)
    b[0].number_input("Connection duration (s)", min_value=0.0, step=0.01, format="%.4f", key="sr_dur")
    for col, f in zip(b[1:], ("spkts", "dpkts", "sbytes")):
        col.number_input(FEATURE_LABELS[f], min_value=0, step=1, key=f"sr_{f}")
    c = st.columns(4)
    for col, f in zip(c, ("dbytes", "sttl", "dttl", "ct_state_ttl")):
        col.number_input(FEATURE_LABELS[f], min_value=0, step=1, key=f"sr_{f}")
    d = st.columns(4)
    d[0].number_input("Connections to same service (last 100)", min_value=0, step=1, key="sr_ct_srv_src")
    d[1].number_input("Connections to same host (last 100)", min_value=0, step=1, key="sr_ct_dst_ltm")

    st.write("")
    if st.button("Check this connection", key="sr_go", type="primary", icon=":material/shield:"):
        s.sr_result = explain.check_connection(bundle, {f: s[f"sr_{f}"] for f in FIELDS})

    r = s.sr_result
    if r:
        st.write("")
        details = [("Verdict", _verdict_tag(r["attack"])),
                   ("Confidence", f'{(r["prob"] if r["attack"] else 1 - r["prob"]) * 100:.1f}%'),
                   ("Attack type", escape(r["category"]) if r["attack"] else "-"), ("Severity", comp.sev_tag(r["severity"]))]
        _verdict(r["prob"], r["attack"], details, r["headline"])
        st.write("")
        _bars_card(r["rows"], r["bias"], "typical")
