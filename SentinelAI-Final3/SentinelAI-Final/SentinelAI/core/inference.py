"""Runs the trained forests over an uploaded dataset and builds the result tables."""
from __future__ import annotations

import time
from typing import Callable

import numpy as np
import pandas as pd

from . import config as C
from .risk import CATEGORY_WEIGHT, DEFAULT_WEIGHT, SEVERITY_MIN, SEVERITY_ORDER, threat_level
from .preprocessing import find_column, normalise_columns, prepare_features, validate

Progress = Callable[[int, int], None]  # (step index, percent)


def run_detection(raw: pd.DataFrame, bundle: dict, file_name: str, progress: Progress | None = None) -> dict:
    """Classify every record. Returns ``{"table": DataFrame, "summary": dict}``."""
    tick = progress or (lambda step, pct: None)
    t0 = time.perf_counter()

    raw = normalise_columns(raw)
    missing = validate(raw)
    tick(1, 20)
    X, _ = prepare_features(raw)
    tick(1, 35)

    n = len(X)
    binary, category = bundle["binary"], bundle["category"]
    classes = binary.classes_
    pred = np.zeros(n, dtype=int)
    conf = np.zeros(n)
    cats = np.full(n, "-", dtype=object)
    step = max(2_000, n // 20)

    for start in range(0, n, step):
        sl = slice(start, min(start + step, n))
        proba = binary.predict_proba(X.iloc[sl])
        idx = proba.argmax(axis=1)
        pred[sl] = classes[idx]
        conf[sl] = proba.max(axis=1)
        atk = np.flatnonzero(pred[sl] == 1)
        if atk.size:
            cats[sl][atk] = category.predict(X.iloc[sl].iloc[atk])
        tick(2, 35 + int(55 * min(start + step, n) / n))

    tick(3, 92)
    src_col, dst_col = find_column(raw, C.SRC_IP_COLS), find_column(raw, C.DST_IP_COLS)
    weights = pd.Series(cats).map(CATEGORY_WEIGHT).fillna(DEFAULT_WEIGHT).to_numpy()
    risk = np.where(pred == 1, np.round(conf * weights * 100, 1), 0.0)
    severity = np.select(
        [(pred == 1) & (risk >= SEVERITY_MIN["Critical"]), (pred == 1) & (risk >= SEVERITY_MIN["High"]),
         (pred == 1) & (risk >= SEVERITY_MIN["Medium"]), pred == 1],
        ["Critical", "High", "Medium", "Low"], default="-")
    table = pd.DataFrame({
        "id": np.arange(1, n + 1),
        "source_ip": raw[src_col].astype(str).to_numpy() if src_col else "-",
        "destination_ip": raw[dst_col].astype(str).to_numpy() if dst_col else "-",
        "proto": X["proto"].str.upper().to_numpy(),
        "service": X["service"].to_numpy(),
        "prediction": np.where(pred == 1, "Attack", "Normal"),
        "confidence": np.round(conf * 100, 2),
        "category": cats,
        "risk": risk,
        "severity": severity,
    })

    attacks = int(pred.sum())
    normal = n - attacks
    cat_counts = table.loc[table["prediction"] == "Attack", "category"].value_counts()

    file_acc = None
    if C.LABEL_COL in raw.columns:
        truth = pd.to_numeric(raw[C.LABEL_COL], errors="coerce")
        ok = truth.notna()
        if ok.any():
            file_acc = float((truth[ok].astype(int).to_numpy() == pred[ok.to_numpy()]).mean())

    summary = {
        "file_name": file_name,
        "total": n, "normal": normal, "attacks": attacks,
        "normal_pct": round(100 * normal / n, 1), "attack_pct": round(100 * attacks / n, 1),
        "avg_confidence": round(float(conf.mean() * 100), 2),
        "high_conf_attacks": int(((pred == 1) & (conf >= 0.95)).sum()),
        "categories": {k: int(v) for k, v in cat_counts.items()},
        "severity_counts": {k: int((severity == k).sum()) for k in SEVERITY_ORDER},
        "threat_score": round(float(risk.mean()), 1),
        "threat_level": threat_level(float(risk.mean())),
        "has_ips": bool(src_col and dst_col),
        "missing_features": missing,
        "file_accuracy": file_acc,
        "seconds": round(time.perf_counter() - t0, 2),
        "analysed_at": time.strftime("%d %b %Y, %H:%M"),
    }
    tick(3, 100)
    return {"table": table, "summary": summary, "features": X}
