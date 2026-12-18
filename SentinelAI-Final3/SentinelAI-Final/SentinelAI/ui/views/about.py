"""7. About / Help"""
from __future__ import annotations

from html import escape

from core.config import DEVELOPER_EMAIL
from ui import components as comp
from ui.icons import icon, logo
from ui.theme import html, page_header

TECH = [("Py", "Python", "#3776ab"), ("Pd", "Pandas", "#6a4dff"), ("Sk", "Scikit-learn", "#f7931e"),
        ("St", "Streamlit", "#ff4b4b"), ("Jl", "Joblib", "#0d9488"), ("Rl", "ReportLab", "#475569")]


def render(bundle: dict) -> None:
    m = bundle["metrics"]
    page_header("About SentinelAI", "How the dashboard works and what powers it.")

    tech = "".join(f'<div class="tech"><i style="background:{c}">{a}</i>{n}</div>' for a, n, c in TECH)
    html(f'''<div class="about-grid">
    <div class="card"><div style="display:flex;gap:14px;align-items:flex-start"><span class="logo-fixed">{logo(46, "ab-logo")}</span>
      <div><div class="card-title" style="margin-bottom:.4rem">About SentinelAI</div>
      <div class="card-sub">SentinelAI is an AI-powered cybersecurity dashboard that uses a Random Forest machine learning model to detect potential cyber threats in network traffic data.</div></div></div></div>
    <div class="card"><div class="card-title">Technologies Used</div><div class="tech-grid">{tech}</div></div>
    <div class="card"><div style="display:flex;gap:12px;align-items:center;margin-bottom:.7rem"><span style="color:#7cb0ff">{icon("database", 30)}</span>
      <div class="card-title" style="margin:0">Dataset</div></div>
      <div class="card-sub"><b style="color:#e9effd">UNSW-NB15</b><br>University of New South Wales<br>Network Intrusion Detection Dataset<br>
      <span style="color:#7cb0ff">Trained on: {escape(m["source"])}</span></div></div>
    <div class="card"><div style="display:flex;gap:12px;align-items:center;margin-bottom:.7rem"><span style="color:#7cb0ff">{icon("help", 30)}</span>
      <div class="card-title" style="margin:0">Need Help?</div></div>
      <div class="card-sub">For any issues or suggestions, please contact the project developer.</div>
      <a class="btn-link" href="mailto:{escape(DEVELOPER_EMAIL)}">Contact</a></div></div>''')

    html('<div class="section-title">Model performance</div>')
    cm = m["confusion"]
    perf = "".join(f"<div><b>{v}</b><span>{k}</span></div>" for k, v in (
        ("Accuracy", f'{m["accuracy"] * 100:.2f}%'), ("Precision", f'{m["precision"] * 100:.2f}%'),
        ("Recall", f'{m["recall"] * 100:.2f}%'), ("F1 score", f'{m["f1"] * 100:.2f}%')))
    cat_acc = f' Attack-type accuracy is {m["category_accuracy"] * 100:.1f}%.' if m.get("category_accuracy") else ""
    summary_line = (f'Evaluated on {m["n_test"]:,} unseen records: {cm["tp"]:,} attacks caught, {cm["fn"]:,} missed and '
                    f'{cm["fp"]:,} false alarms.{cat_acc} Trained on {m["n_train"]:,} records on {m["trained_at"]}.')
    html(f'''<div class="card"><div class="perf">{perf}</div>
    <p class="card-sub" style="margin:0">{summary_line}</p></div>''')
    html(f'<div class="section-title">What the model pays attention to</div><div class="card">{comp.feature_bars(m["top_features"])}</div>')
