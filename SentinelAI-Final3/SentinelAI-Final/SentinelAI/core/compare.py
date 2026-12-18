"""Train four algorithms on the same data and compare them. Result is cached in models/comparison.json."""
from __future__ import annotations

import json
import time

import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, precision_score, recall_score, roc_auc_score, roc_curve
from sklearn.pipeline import Pipeline
from sklearn.tree import DecisionTreeClassifier

from . import config as C
from .model import _binary_target, preprocessor, training_frames
from .preprocessing import prepare_features

CACHE = C.MODELS_DIR / "comparison.json"
GRID = np.linspace(0, 1, 101)

CANDIDATES = {
    "Random Forest": (False, lambda: RandomForestClassifier(n_estimators=100, max_depth=22, min_samples_leaf=2,
                                                            class_weight="balanced_subsample", n_jobs=-1, random_state=42)),
    "Decision Tree": (False, lambda: DecisionTreeClassifier(max_depth=18, min_samples_leaf=2, class_weight="balanced", random_state=42)),
    "Gradient Boosting": (False, lambda: HistGradientBoostingClassifier(max_iter=200, random_state=42)),
    "Logistic Regression": (True, lambda: LogisticRegression(max_iter=400, class_weight="balanced")),
}


def load() -> dict | None:
    try:
        return json.loads(CACHE.read_text()) if CACHE.exists() else None
    except Exception:
        return None


def run(progress=None) -> dict:
    """Fit every candidate (can take a minute on the full dataset) and cache the numbers."""
    tr, te, source = training_frames()
    Xtr, _ = prepare_features(tr)
    Xte, _ = prepare_features(te)
    ytr, yte = _binary_target(tr), _binary_target(te)

    out = {}
    for i, (name, (scaled, make)) in enumerate(CANDIDATES.items()):
        if progress:
            progress(i, name)
        pipe = Pipeline([("prep", preprocessor(scaled)), ("clf", make())])
        t0 = time.perf_counter()
        pipe.fit(Xtr, ytr)
        fit_s = time.perf_counter() - t0
        t0 = time.perf_counter()
        proba = pipe.predict_proba(Xte)[:, 1]
        pred = (proba >= 0.5).astype(int)
        ms_per_1k = 1000 * (time.perf_counter() - t0) / len(Xte) * 1000
        fpr, tpr, _ = roc_curve(yte, proba)
        tn, fp, fn, tp = confusion_matrix(yte, pred, labels=[0, 1]).ravel()
        out[name] = {
            "accuracy": float(accuracy_score(yte, pred)), "precision": float(precision_score(yte, pred, zero_division=0)),
            "recall": float(recall_score(yte, pred, zero_division=0)), "f1": float(f1_score(yte, pred, zero_division=0)),
            "auc": float(roc_auc_score(yte, proba)), "fit_seconds": round(fit_s, 1), "ms_per_1000": round(ms_per_1k, 1),
            "confusion": {"tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp)},
            "roc": [round(float(v), 4) for v in np.interp(GRID, fpr, tpr)],
        }
    result = {"source": source, "n_train": int(len(tr)), "n_test": int(len(te)), "models": out,
              "generated_at": time.strftime("%Y-%m-%d %H:%M")}
    C.MODELS_DIR.mkdir(exist_ok=True)
    CACHE.write_text(json.dumps(result))
    return result
