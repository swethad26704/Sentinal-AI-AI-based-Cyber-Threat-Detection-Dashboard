"""Random Forest training, persistence and loading for SentinelAI."""
from __future__ import annotations

import json
import time
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OrdinalEncoder

from . import config as C
from .preprocessing import prepare_features
from .synthetic import generate


def preprocessor(scaled: bool = False) -> ColumnTransformer:
    """Column handling shared by every model. ``scaled`` = one-hot + standardised (for linear models)."""
    from sklearn.preprocessing import OneHotEncoder, StandardScaler

    imputer = SimpleImputer(strategy="median", keep_empty_features=True)
    if scaled:
        cat = OneHotEncoder(handle_unknown="ignore")
        num = Pipeline([("imp", imputer), ("scale", StandardScaler())])
    else:
        cat = OrdinalEncoder(handle_unknown="use_encoded_value", unknown_value=-1)
        num = imputer
    return ColumnTransformer([("cat", cat, C.CATEGORICAL), ("num", num, C.NUMERIC)])


def _pipeline(n_estimators: int, max_depth: int | None) -> Pipeline:
    prep = preprocessor()
    rf = RandomForestClassifier(
        n_estimators=n_estimators, max_depth=max_depth, min_samples_leaf=2,
        class_weight="balanced_subsample", n_jobs=-1, random_state=42,
    )
    return Pipeline([("prep", prep), ("rf", rf)])


def _binary_target(df: pd.DataFrame) -> pd.Series:
    return pd.to_numeric(df[C.LABEL_COL], errors="coerce").fillna(0).astype(int)


def _category_target(df: pd.DataFrame) -> pd.Series:
    return df[C.CATEGORY_COL].astype(str).str.strip().str.title().replace({"Dos": "DoS"})


def _normalise_columns(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = [str(c).strip().lower() for c in df.columns]
    return df


def train(train_df: pd.DataFrame, test_df: pd.DataFrame | None = None, source: str = "synthetic") -> dict:
    """Fit the binary + attack-category forests and return the model bundle."""
    t0 = time.time()
    train_df, test_df = _normalise_columns(train_df), (None if test_df is None else _normalise_columns(test_df))
    if test_df is None:
        train_df, test_df = train_test_split(train_df, test_size=0.2, random_state=42, stratify=_binary_target(train_df))

    Xtr, _ = prepare_features(train_df)
    Xte, _ = prepare_features(test_df)
    ytr, yte = _binary_target(train_df), _binary_target(test_df)

    binary = _pipeline(n_estimators=100, max_depth=22).fit(Xtr, ytr)
    pred = binary.predict(Xte)

    # second forest: which kind of attack is it?
    atk = ytr.to_numpy() == 1
    cat_y = _category_target(train_df)[atk]
    category = _pipeline(n_estimators=80, max_depth=22).fit(Xtr[atk], cat_y)
    atk_te = yte.to_numpy() == 1
    cat_acc = float(accuracy_score(_category_target(test_df)[atk_te], category.predict(Xte[atk_te]))) if atk_te.any() else None

    names = C.CATEGORICAL + C.NUMERIC
    imp = pd.Series(binary.named_steps["rf"].feature_importances_, index=names).sort_values(ascending=False)
    tn, fp, fn, tp = confusion_matrix(yte, pred, labels=[0, 1]).ravel()

    metrics = {
        "source": source,
        "accuracy": float(accuracy_score(yte, pred)),
        "precision": float(precision_score(yte, pred, zero_division=0)),
        "recall": float(recall_score(yte, pred, zero_division=0)),
        "f1": float(f1_score(yte, pred, zero_division=0)),
        "category_accuracy": cat_acc,
        "confusion": {"tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp)},
        "top_features": [{"name": k, "importance": float(v)} for k, v in imp.head(8).items()],
        "n_train": int(len(train_df)), "n_test": int(len(test_df)),
        "n_features": len(names), "n_trees": 100,
        "trained_at": time.strftime("%Y-%m-%d %H:%M"),
        "train_seconds": round(time.time() - t0, 1),
    }
    return {"binary": binary, "category": category, "metrics": metrics}


def save(bundle: dict) -> None:
    C.MODELS_DIR.mkdir(exist_ok=True)
    joblib.dump(bundle, C.MODEL_PATH, compress=3)
    C.METRICS_PATH.write_text(json.dumps(bundle["metrics"], indent=2))


def load() -> dict | None:
    """Load the saved bundle. Returns None if missing or incompatible."""
    if not C.MODEL_PATH.exists():
        return None
    try:
        bundle = joblib.load(C.MODEL_PATH)
        return bundle if {"binary", "category", "metrics"} <= set(bundle) else None
    except Exception:
        return None


def training_frames() -> tuple[pd.DataFrame, pd.DataFrame, str]:
    """(train, test, source label), split exactly as ``train`` does so results are comparable."""
    real = _read_real()
    if real is not None:
        tr, te, source = real[0], real[1], "UNSW-NB15"
    else:
        tr, te, source = generate(30_000, seed=7), None, "Synthetic (UNSW-NB15 schema)"
    tr = _normalise_columns(tr)
    if te is None:
        tr, te = train_test_split(tr, test_size=0.2, random_state=42, stratify=_binary_target(tr))
    else:
        te = _normalise_columns(te)
    return tr, te, source


def _read_real() -> tuple[pd.DataFrame, pd.DataFrame | None] | None:
    if not C.REAL_TRAIN_PATH.exists():
        return None
    tr = pd.read_csv(C.REAL_TRAIN_PATH)
    te = pd.read_csv(C.REAL_TEST_PATH) if C.REAL_TEST_PATH.exists() else None
    return tr, te


def train_and_save() -> dict:
    """Train on the real UNSW-NB15 files if present, otherwise on synthetic data."""
    real = _read_real()
    if real is not None:
        bundle = train(real[0], real[1], source="UNSW-NB15")
    else:
        bundle = train(generate(30_000, seed=7), source="Synthetic (UNSW-NB15 schema)")
    save(bundle)
    return bundle


def ensure_model() -> dict:
    """Return a ready model, training one automatically on the first run."""
    return load() or train_and_save()
