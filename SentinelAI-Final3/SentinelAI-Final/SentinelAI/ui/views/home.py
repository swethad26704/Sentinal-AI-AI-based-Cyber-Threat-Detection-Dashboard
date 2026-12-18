"""1. Home / Welcome"""
from __future__ import annotations

import streamlit as st

from ui.icons import hero_shield, icon, logo
from ui.state import go
from ui.theme import html

STEPS = [
    ("upload", "Upload CSV<br>File"),
    ("analysis", "AI Analysis<br>(Random Forest)"),
    ("shield-check", "Detect Normal<br>or Attack"),
    ("report", "View Results<br>&amp; Download Report"),
]


def render(bundle: dict) -> None:
    m = bundle["metrics"]
    left, right = st.columns([1.12, 1], gap="large")
    with left:
        steps = "".join(f'<div class="step"><div class="ic">{icon(i, 24)}</div>{t}</div>' for i, t in STEPS)
        html(f'''<div class="hero-marker"></div>
        <div class="hero-brand">{logo(54, "hero-logo")}<span>SentinelAI</span></div>
        <h2 class="hero-sub">AI-Based Cyber Threat Detection Dashboard</h2>
        <p class="hero-copy">Upload network traffic data and let our machine learning model detect potential cyber threats with high accuracy.</p>
        <div class="steps">{steps}</div>''')
        st.button("Get Started", key="cta_start", type="primary", icon=":material/arrow_forward:", on_click=go, args=("upload",))
    with right:
        html(hero_shield())

    html(f'''<div class="stats">
    <div class="stat"><b>{m["accuracy"] * 100:.1f}%</b><span>Model accuracy (hold-out test)</span></div>
    <div class="stat"><b>{m["n_features"]}</b><span>Traffic features analysed</span></div>
    <div class="stat"><b>{m["n_trees"]}</b><span>Decision trees in the forest</span></div>
    <div class="stat"><b>9</b><span>Attack families recognised</span></div></div>''')
