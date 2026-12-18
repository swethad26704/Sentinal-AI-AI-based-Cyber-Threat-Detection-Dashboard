from __future__ import annotations

import numpy as np
import pandas as pd

from . import config as C
from .risk import FEATURE_LABELS

NAMES = C.CATEGORICAL + C.NUMERIC  # column order produced by the preprocessor


def contributions(pipeline, X: pd.DataFrame) -> tuple[float, pd.Series, float]:
    """Return (bias, contribution per feature in probability, attack probability) for ONE row."""
    prep, rf = pipeline.named_steps["prep"], pipeline.named_steps["rf"]
    Xt = np.asarray(prep.transform(X.iloc[[0]]), dtype=np.float32)
    atk = list(rf.classes_).index(1)
    contrib = np.zeros(len(NAMES))
    bias = 0.0
    for est in rf.estimators_:
        tree = est.tree_
        value = tree.value[:, 0, :]
        p = (value / value.sum(axis=1, keepdims=True))[:, atk]
        path = est.decision_path(Xt).indices
        bias += p[path[0]]
        for a, b in zip(path[:-1], path[1:]):
            contrib[tree.feature[a]] += p[b] - p[a]
    n = len(rf.estimators_)
    bias /= n
    contrib /= n
    return float(bias), pd.Series(contrib, index=NAMES), float(bias + contrib.sum())


def fmt_value(v) -> str:
    if isinstance(v, str):
        return v.upper() if len(v) <= 5 else v
    if v is None or (isinstance(v, float) and np.isnan(v)):
        return "n/a"
    v = float(v)
    if v == int(v) and abs(v) < 1e12:
        return f"{int(v):,}"
    return f"{v:.4g}"


def explain_rows(contrib: pd.Series, row: pd.Series, typical: pd.Series | None, top: int = 10) -> list[dict]:
    """The `top` most influential features, ready for display."""
    order = contrib.abs().sort_values(ascending=False).head(top).index
    out = []
    for name in order:
        out.append({
            "name": name, "label": FEATURE_LABELS.get(name, name), "points": float(contrib[name] * 100),
            "value": fmt_value(row[name]),
            "typical": fmt_value(typical[name]) if typical is not None and name in typical.index else "",
        })
    return out


def typical_values(X: pd.DataFrame, is_normal: np.ndarray) -> pd.Series:
    """Median of every numeric feature over the records classified Normal (all records if too few)."""
    sel = X.loc[is_normal] if is_normal.sum() >= 20 else X
    return sel[C.NUMERIC].median()


def headline(rows: list[dict], n: int = 3, attack: bool = True) -> str:
    """One readable sentence about the strongest push toward the predicted class."""
    drivers = [r for r in rows if (r["points"] > 0) == attack][:n]
    if not drivers:
        return "No single feature stood out."
    parts = []
    for r in drivers:
        t = f" (typical normal: {r['typical']})" if r["typical"] else ""
        parts.append(f"{r['label'].lower()} of {r['value']}{t}")
    return ("Flagged mainly because of " if attack else "Looks normal mainly because of ") + "; ".join(parts) + "."


def training_medians(pipeline) -> pd.Series:
    """Median of every numeric feature in the training data (stored inside the fitted imputer)."""
    imputer = pipeline.named_steps["prep"].named_transformers_["num"]
    return pd.Series(imputer.statistics_, index=C.NUMERIC)


def check_connection(bundle: dict, inputs: dict) -> dict:
    """Classify one hand-entered connection and explain the decision."""
    from .presets import derive
    from .risk import CATEGORY_WEIGHT, DEFAULT_WEIGHT, severity_label
    from .preprocessing import prepare_features

    X, _ = prepare_features(pd.DataFrame([derive(inputs)]))
    bias, contrib, prob = contributions(bundle["binary"], X)
    attack = prob >= 0.5
    category = str(bundle["category"].predict(X)[0]) if attack else "-"
    risk = round(prob * CATEGORY_WEIGHT.get(category, DEFAULT_WEIGHT) * 100, 1) if attack else 0.0
    rows = explain_rows(contrib, X.iloc[0], training_medians(bundle["binary"]))
    return {"prob": prob, "attack": attack, "category": category, "risk": risk,
            "severity": severity_label(risk) if attack else "-", "rows": rows, "bias": bias,
            "headline": headline(rows, attack=attack)}
