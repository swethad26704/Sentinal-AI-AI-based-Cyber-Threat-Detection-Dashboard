"""Reusable visual blocks: KPI cards, charts, tables. All pure HTML/SVG (no extra dependencies)."""
from __future__ import annotations

import math
from html import escape

import pandas as pd

from core.risk import SEVERITY_COLOR, SEVERITY_ORDER

from .icons import icon

PALETTE = ["#f43f5e", "#f97316", "#f59e0b", "#a78bfa", "#818cf8", "#38bdf8", "#2dd4bf", "#94a3b8", "#64748b"]


def compact(n: float) -> str:
    n = float(n)
    for div, suffix in ((1e9, "B"), (1e6, "M"), (1e3, "K")):
        if n >= div:
            v = n / div
            return f"{v:.0f}{suffix}" if v >= 100 or v == int(v) else f"{v:.1f}{suffix}"
    return f"{n:.0f}"


def _nice_ceil(v: float) -> float:
    if v <= 0:
        return 1
    exp = 10 ** math.floor(math.log10(v))
    for m in (1, 2, 2.5, 5, 10):
        if v <= m * exp:
            return m * exp
    return 10 * exp


# ---------------------------------------------------------------- KPI cards
def kpi(label: str, value: str, sub: str = "", tone: str = "blue") -> str:
    sub_html = f'<div class="kpi-sub">{escape(sub)}</div>' if sub else ""
    return f'<div class="kpi kpi-{tone}"><div class="kpi-label">{escape(label)}</div><div class="kpi-value">{escape(value)}</div>{sub_html}</div>'


def kpi_row(s: dict) -> str:
    return ('<div class="kpis">'
            + kpi("Total Records", f"{s['total']:,}", "", "blue")
            + kpi("Normal Traffic", f"{s['normal']:,}", f"({s['normal_pct']}%)", "green")
            + kpi("Detected Attacks", f"{s['attacks']:,}", f"({s['attack_pct']}%)", "red")
            + kpi("Attack Percentage", f"{s['attack_pct']}%", "", "violet")
            + '</div>')


# ---------------------------------------------------------------- charts
def donut_card(s: dict) -> str:
    r, c = 70, 2 * math.pi * 70
    normal_len = c * s["normal"] / max(s["total"], 1)
    svg = f'''<svg viewBox="0 0 200 200" role="img" aria-label="Normal {s['normal_pct']} percent, attack {s['attack_pct']} percent">
    <circle cx="100" cy="100" r="{r}" fill="none" stroke="#f43f5e" stroke-width="26"/>
    <circle cx="100" cy="100" r="{r}" fill="none" stroke="#2f6bff" stroke-width="26" stroke-dasharray="{normal_len:.2f} {c:.2f}" transform="rotate(-90 100 100)"/>
    <circle cx="100" cy="100" r="53" fill="#0a1636"/>
    <text x="100" y="99" text-anchor="middle" font-size="25" font-weight="700" fill="#e9effd" style="font-family:Inter,sans-serif">{s['attack_pct']}%</text>
    <text x="100" y="120" text-anchor="middle" font-size="11" fill="#8d9bbf" style="font-family:Inter,sans-serif">flagged</text></svg>'''
    legend = (f'<div class="legend"><div class="lg"><i style="background:#2f6bff"></i>Normal<b>{s["normal_pct"]}%</b></div>'
              f'<div class="lg"><i style="background:#f43f5e"></i>Attack<b>{s["attack_pct"]}%</b></div></div>')
    return f'<div class="card tall"><div class="card-title">Traffic Classification</div><div class="donut-wrap">{svg}{legend}</div></div>'


def _bar_path(x: float, y: float, w: float, h: float, r: float = 7) -> str:
    r = min(r, h, w / 2)
    return f"M{x},{y + h}V{y + r}Q{x},{y} {x + r},{y}H{x + w - r}Q{x + w},{y} {x + w},{y + r}V{y + h}Z"


def bars_card(s: dict) -> str:
    W, H, L, T, B = 380, 215, 46, 26, 34
    ymax = _nice_ceil(max(s["normal"], s["attacks"], 1) * 1.05)
    ph = H - T - B

    def y_of(v):
        return T + ph * (1 - v / ymax)

    grid = "".join(
        f'<line x1="{L}" x2="{W - 8}" y1="{y_of(v):.1f}" y2="{y_of(v):.1f}" stroke="#172b5e" stroke-dasharray="3 4"/>'
        f'<text x="{L - 8}" y="{y_of(v) + 4:.1f}" text-anchor="end">{compact(v)}</text>' for v in (0, ymax / 2, ymax))
    bw, xs = 92, (L + 52, L + 52 + 130 + 8)
    out = ""
    for x, v, grad, label in ((xs[0], s["normal"], "bn", "Normal"), (xs[1], s["attacks"], "ba", "Attack")):
        h = max(ph * v / ymax, 2)
        out += (f'<path d="{_bar_path(x, T + ph - h, bw, h)}" fill="url(#{grad})"/>'
                f'<text class="val" x="{x + bw / 2}" y="{T + ph - h - 8:.1f}" text-anchor="middle">{v:,}</text>'
                f'<text x="{x + bw / 2}" y="{H - 10}" text-anchor="middle">{label}</text>')
    svg = (f'<svg class="chart-svg" viewBox="0 0 {W} {H}" role="img" aria-label="Normal versus attack record counts">'
           '<defs><linearGradient id="bn" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3b82ff"/><stop offset="1" stop-color="#1546c9"/></linearGradient>'
           '<linearGradient id="ba" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fb5f7b"/><stop offset="1" stop-color="#b61f45"/></linearGradient></defs>'
           f'{grid}{out}</svg>')
    return f'<div class="card tall"><div class="card-title">Traffic Distribution</div>{svg}</div>'


def category_card(s: dict) -> str:
    cats = s["categories"]
    if not cats:
        body = '<div class="card-sub">No attacks were detected in this file.</div>'
    else:
        top = max(cats.values())
        rows = "".join(
            f'<div class="hrow"><span>{escape(k)}</span><span class="track"><i class="fill" style="width:{100 * v / top:.1f}%;background:{PALETTE[i % len(PALETTE)]}"></i></span>'
            f'<span class="num">{v:,}</span></div>' for i, (k, v) in enumerate(cats.items()))
        body = f'<div class="hbars">{rows}</div>'
    return f'<div class="card tall"><div class="card-title">Attack Categories</div>{body}</div>'


def feature_bars(features: list[dict]) -> str:
    top = max((f["importance"] for f in features), default=1)
    rows = "".join(
        f'<div class="hrow"><span>{escape(f["name"])}</span><span class="track"><i class="fill" style="width:{100 * f["importance"] / top:.1f}%;background:linear-gradient(90deg,#2f6bff,#38bdf8)"></i></span>'
        f'<span class="num">{f["importance"] * 100:.1f}%</span></div>' for f in features)
    return f'<div class="hbars">{rows}</div>'


def insights_card(s: dict, metrics: dict) -> str:
    top = next(iter(s["categories"].items()), None)
    items = [
        ("red", "shield-check", f"{s['attack_pct']}% flagged", f"{s['attacks']:,} of {s['total']:,} records look like potential threats."),
        ("green", "check", f"{metrics['accuracy'] * 100:.1f}% model accuracy", "Measured on the held-out test split during training."),
        ("blue", "gauge", f"{s['avg_confidence']}% avg. confidence", f"{s['high_conf_attacks']:,} attacks were flagged at 95% confidence or higher."),
        ("amber", "target", f"Top attack: {top[0]}" if top else "No attacks found", f"{top[1]:,} records, the most frequent type." if top else "Traffic looks clean."),
    ]
    cells = "".join(f'<div class="ins"><div class="ins-ic {t}">{icon(i, 20)}</div><div><b>{escape(h)}</b><span>{escape(d)}</span></div></div>'
                    for t, i, h, d in items)
    extra = ""
    if s.get("file_accuracy") is not None:
        extra = (f'<p class="card-sub" style="margin:1rem 0 0">Your file contained labels. SentinelAI matched '
                 f'<b style="color:#e9effd">{s["file_accuracy"] * 100:.2f}%</b> of them.</p>')
    return f'<div class="card tall"><div class="card-title">Quick Insights</div><div class="insights">{cells}</div>{extra}</div>'


# ---------------------------------------------------------------- tables
def prediction_table(df: pd.DataFrame, has_ips: bool) -> str:
    c2, c3 = ("Source IP", "Destination IP") if has_ips else ("Protocol", "Service")
    k2, k3 = ("source_ip", "destination_ip") if has_ips else ("proto", "service")
    head = f"<tr><th>#</th><th>{c2}</th><th>{c3}</th><th>Prediction</th><th>Confidence</th><th>Attack Category</th><th>Severity</th></tr>"
    rows = []
    for r in df.itertuples(index=False):
        d = r._asdict()
        atk = d["prediction"] == "Attack"
        cat = escape(str(d["category"])) if atk else '<span class="dim">-</span>'
        rows.append(
            f'<tr><td class="idx">{d["id"]}</td><td>{escape(str(d[k2]))}</td><td>{escape(str(d[k3]))}</td>'
            f'<td><span class="tag tag-{"attack" if atk else "normal"}">{d["prediction"]}</span></td>'
            f'<td><span class="conf">{d["confidence"]:.2f}%<i><b style="width:{d["confidence"]:.0f}%"></b></i></span></td><td>{cat}</td><td>{sev_tag(d.get("severity", "-"))}</td></tr>')
    if not rows:
        rows.append('<tr><td colspan="7" class="dim" style="text-align:center;padding:2rem">No records match your filters.</td></tr>')
    return f'<div class="tbl-wrap"><table class="dt"><thead>{head}</thead><tbody>{"".join(rows)}</tbody></table></div>'


def preview_table(df: pd.DataFrame) -> str:
    head = "".join(f"<th>{escape(str(c))}</th>" for c in df.columns)
    body = "".join("<tr>" + "".join(f"<td>{escape(str(v))}</td>" for v in row) + "</tr>" for row in df.itertuples(index=False))
    return f'<div class="tbl-wrap"><table class="dt"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'


# ---------------------------------------------------------------- severity / threat
def sev_tag(label: str) -> str:
    if label not in SEVERITY_COLOR:
        return '<span class="dim">-</span>'
    return f'<span class="sev sev-{label.lower()}">{label}</span>'


def severity_card(s: dict) -> str:
    counts, total = s["severity_counts"], max(s["attacks"], 1)
    rows = "".join(
        f'<div class="hrow"><span>{k}</span><span class="track"><i class="fill" style="width:{100 * counts[k] / total:.1f}%;background:{SEVERITY_COLOR[k]}"></i></span>'
        f'<span class="num">{counts[k]:,}</span></div>' for k in SEVERITY_ORDER)
    return (f'<div class="card tall"><div class="card-title">Severity of Detected Attacks</div><div class="hbars">{rows}</div>'
            '<p class="card-sub" style="margin:1rem 0 0">Severity = model confidence x how dangerous the attack family is '
            '(worms, backdoors and shellcode rank highest, reconnaissance lowest).</p></div>')


def threat_level_card(s: dict) -> str:
    lvl = s["threat_level"]
    return (f'<div class="card tall lvl lvl-{lvl.lower()}"><div class="card-title">Overall Threat Level</div>'
            f'<div class="lvl-name">{lvl}</div><div class="lvl-score">{s["threat_score"]} <span>/ 100</span></div>'
            f'<p class="card-sub" style="margin:.8rem 0 0">Average severity across all {s["total"]:,} records '
            f'(normal traffic counts as zero). {s["attacks"]:,} records were flagged as attacks.</p></div>')


def ip_table(df: pd.DataFrame, title: str, empty: str) -> str:
    if df.empty:
        body = f'<p class="card-sub">{escape(empty)}</p>'
    else:
        rows = "".join(
            f'<tr><td>{escape(str(r.ip))}</td><td>{r.attacks:,} <span class="dim">({100 * r.attacks / max(r.total, 1):.0f}% of its flows)</span></td>'
            f'<td>{r.avg_risk:.0f}</td><td>{escape(str(r.top_category))}</td></tr>' for r in df.itertuples(index=False))
        body = ('<div class="tbl-wrap"><table class="dt compact"><thead><tr><th>IP address</th><th>Attacks</th>'
                f'<th>Severity</th><th>Main attack</th></tr></thead><tbody>{rows}</tbody></table></div>')
    return f'<div class="card"><div class="card-title">{escape(title)}</div>{body}</div>'


def rate_card(df: pd.DataFrame, title: str) -> str:
    top = max(df["attacks"].max(), 1) if len(df) else 1
    rows = "".join(
        f'<div class="hrow"><span>{escape("(unspecified)" if str(r.name) == "-" else str(r.name))}</span><span class="track"><i class="fill" style="width:{100 * r.attacks / top:.1f}%;background:linear-gradient(90deg,#f43f5e,#f97316)"></i></span>'
        f'<span class="num">{r.attacks:,}</span></div>' for r in df.itertuples(index=False))
    return f'<div class="card"><div class="card-title">{escape(title)}</div><div class="hbars">{rows}</div></div>'


def danger_table(df: pd.DataFrame, has_ips: bool) -> str:
    rows = "".join(
        f'<tr><td class="idx">{r.id}</td><td>{escape(str(r.source_ip if has_ips else r.proto))}</td>'
        f'<td>{escape(str(r.destination_ip if has_ips else r.service))}</td><td>{escape(str(r.category))}</td>'
        f'<td>{r.confidence:.2f}%</td><td>{r.risk:.0f}</td><td>{sev_tag(r.severity)}</td></tr>' for r in df.itertuples(index=False))
    a, b = ("Source IP", "Destination IP") if has_ips else ("Protocol", "Service")
    return ('<div class="tbl-wrap"><table class="dt"><thead><tr><th>Record</th>'
            f'<th>{a}</th><th>{b}</th><th>Attack type</th><th>Confidence</th><th>Severity score</th><th>Level</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


# ---------------------------------------------------------------- explainability
def gauge(prob: float) -> str:
    """Half-circle gauge showing the attack probability."""
    arc = math.pi * 80
    colour = "#f43f5e" if prob >= .5 else "#10b981"
    return (f'<svg class="gauge" viewBox="0 0 200 120" role="img" aria-label="Attack probability {prob * 100:.0f} percent">'
            '<path d="M20 100 A80 80 0 0 1 180 100" fill="none" stroke="#12285a" stroke-width="16" stroke-linecap="round"/>'
            f'<path d="M20 100 A80 80 0 0 1 180 100" fill="none" stroke="{colour}" stroke-width="16" stroke-linecap="round" '
            f'stroke-dasharray="{arc * prob:.1f} {arc:.1f}"/>'
            f'<text x="100" y="92" text-anchor="middle" style="font:700 30px Inter,sans-serif;fill:#e9effd">{prob * 100:.0f}%</text>'
            '<text x="100" y="112" text-anchor="middle" style="font:500 11px Inter,sans-serif;fill:#8d9bbf">attack probability</text></svg>')


def contribution_bars(rows: list[dict], typical_label: str = "typical normal") -> str:
    if not rows:
        return ""
    top = max(abs(r["points"]) for r in rows) or 1
    out = ""
    for r in rows:
        w = 50 * abs(r["points"]) / top
        side = "pos" if r["points"] > 0 else "neg"
        pos = f"left:50%;width:{w:.1f}%" if r["points"] > 0 else f"right:50%;width:{w:.1f}%"
        typ = f' | <em>{typical_label}: {escape(r["typical"])}</em>' if r["typical"] else ""
        out += (f'<div class="cb-row"><div class="cb-name"><b>{escape(r["label"])}</b><span>value: {escape(r["value"])}{typ}</span></div>'
                f'<div class="cb-bar"><i></i><b class="{side}" style="{pos}"></b></div>'
                f'<div class="cb-pts {side}">{r["points"]:+.1f}</div></div>')
    return (f'<div class="cb"><div class="cb-head"><span>Pushes toward <b class="neg">Normal</b></span>'
            f'<span>Pushes toward <b class="pos">Attack</b></span></div>{out}</div>')


# ---------------------------------------------------------------- model comparison
LINE_COLORS = {"Random Forest": "#38bdf8", "Gradient Boosting": "#a78bfa", "Decision Tree": "#f59e0b", "Logistic Regression": "#34d399"}


def roc_chart(models: dict) -> str:
    W, H, L, T, R, B = 400, 330, 44, 14, 12, 40
    pw, ph = W - L - R, H - T - B
    grid = "".join(
        f'<line x1="{L + pw * v}" x2="{L + pw * v}" y1="{T}" y2="{T + ph}" stroke="#172b5e" stroke-dasharray="3 4"/>'
        f'<line x1="{L}" x2="{L + pw}" y1="{T + ph * (1 - v)}" y2="{T + ph * (1 - v)}" stroke="#172b5e" stroke-dasharray="3 4"/>'
        f'<text x="{L + pw * v}" y="{H - 22}" text-anchor="middle">{v:g}</text>'
        f'<text x="{L - 8}" y="{T + ph * (1 - v) + 4}" text-anchor="end">{v:g}</text>' for v in (0, .25, .5, .75, 1))
    lines = ""
    for name, m in models.items():
        pts = [(0, 0)] + [(i / (len(m["roc"]) - 1), t) for i, t in enumerate(m["roc"])]
        d = "M" + " L".join(f"{L + x * pw:.1f},{T + (1 - y) * ph:.1f}" for x, y in pts)
        width = 3 if name == "Random Forest" else 2
        lines += f'<path d="{d}" fill="none" stroke="{LINE_COLORS.get(name, "#fff")}" stroke-width="{width}" stroke-linejoin="round"/>'
    diag = f'<line x1="{L}" y1="{T + ph}" x2="{L + pw}" y2="{T}" stroke="#5d6b92" stroke-dasharray="5 5"/>'
    labels = (f'<text x="{L + pw / 2}" y="{H - 4}" text-anchor="middle">False positive rate</text>'
              f'<text x="12" y="{T + ph / 2}" text-anchor="middle" transform="rotate(-90 12 {T + ph / 2})">True positive rate</text>')
    legend = "".join(f'<div class="lg"><i style="background:{LINE_COLORS.get(n, "#fff")}"></i>{escape(n)}<b>AUC {m["auc"]:.3f}</b></div>'
                     for n, m in models.items())
    return (f'<div class="card"><div class="card-title">ROC Curves (higher and further left is better)</div>'
            f'<svg class="chart-svg" viewBox="0 0 {W} {H}" role="img" aria-label="ROC curves">{grid}{diag}{lines}{labels}</svg>'
            f'<div class="legend" style="margin-top:.6rem">{legend}</div></div>')


def metrics_table(models: dict, in_use: str = "Random Forest") -> str:
    cols = [("accuracy", "Accuracy", True, "pct"), ("precision", "Precision", True, "pct"), ("recall", "Recall", True, "pct"),
            ("f1", "F1 score", True, "pct"), ("auc", "ROC AUC", True, "auc"), ("fit_seconds", "Training time", False, "s"),
            ("ms_per_1000", "Speed per 1,000 rows", False, "ms")]
    best = {k: (max if hi else min)(m[k] for m in models.values()) for k, _, hi, _ in cols}

    def fmt(v, kind):
        return {"pct": f"{v * 100:.2f}%", "auc": f"{v:.3f}", "s": f"{v:.1f} s", "ms": f"{v:.1f} ms"}[kind]

    head = "<th>Model</th>" + "".join(f"<th>{lbl}</th>" for _, lbl, _, _ in cols)
    rows = ""
    for name, m in models.items():
        badge = ' <span class="pill ok">in use</span>' if name == in_use else ""
        cells = "".join(f'<td class="{"best" if m[k] == best[k] else ""}">{fmt(m[k], kind)}</td>' for k, _, _, kind in cols)
        rows += f"<tr><td><b>{escape(name)}</b>{badge}</td>{cells}</tr>"
    return (f'<div class="tbl-wrap"><table class="dt"><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table></div>'
            '<p class="card-sub" style="margin:.6rem 0 0">Green marks the best value in each column.</p>')


def confusion_matrix(cm: dict, title: str) -> str:
    total = max(sum(cm.values()), 1)

    def cell(v, kind, label):
        return f'<div class="cm-cell cm-{kind}"><b>{v:,}</b><span>{100 * v / total:.1f}% | {label}</span></div>'

    return (f'<div class="card"><div class="card-title">Confusion Matrix: {escape(title)}</div><div class="cm">'
            '<div></div><div class="cm-h">Predicted Normal</div><div class="cm-h">Predicted Attack</div>'
            f'<div class="cm-v">Actually Normal</div>{cell(cm["tn"], "good", "correct")}{cell(cm["fp"], "bad", "false alarm")}'
            f'<div class="cm-v">Actually Attack</div>{cell(cm["fn"], "bad", "missed attack")}{cell(cm["tp"], "good", "caught")}'
            '</div></div>')
