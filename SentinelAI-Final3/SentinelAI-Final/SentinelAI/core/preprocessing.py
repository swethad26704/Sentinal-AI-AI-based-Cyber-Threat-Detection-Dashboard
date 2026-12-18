"""Turns an arbitrary uploaded CSV into the exact feature matrix the model expects."""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import config as C


class DataValidationError(ValueError):
    """Raised when an uploaded file cannot be analysed."""


def normalise_columns(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = [str(c).strip().lower() for c in df.columns]
    return df.loc[:, ~pd.Index(df.columns).duplicated()]


def prepare_features(df: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    """Return (X, missing_feature_names). Missing columns become NaN and are imputed."""
    df = normalise_columns(df)
    missing = [c for c in C.FEATURES if c not in df.columns]
    X = pd.DataFrame(index=df.index)
    for col in C.CATEGORICAL:
        if col in df.columns:
            X[col] = df[col].astype(str).str.strip().str.lower().replace({"nan": "-", "": "-"})
        else:
            X[col] = "-"
    for col in C.NUMERIC:
        if col in df.columns:
            X[col] = pd.to_numeric(df[col], errors="coerce").replace([np.inf, -np.inf], np.nan)
        else:
            X[col] = np.nan
    return X[C.FEATURES], missing


def validate(df: pd.DataFrame) -> list[str]:
    """Check an uploaded frame; return the list of missing features or raise."""
    if df is None or df.empty:
        raise DataValidationError("The file is empty. Upload a CSV that contains network traffic records.")
    _, missing = prepare_features(df.head(5))
    coverage = 1 - len(missing) / len(C.FEATURES)
    if coverage < C.MIN_FEATURE_COVERAGE:
        raise DataValidationError(
            f"Only {len(C.FEATURES) - len(missing)} of {len(C.FEATURES)} expected UNSW-NB15 features "
            "were found. Check that the CSV has a header row with the original column names "
            "(dur, proto, service, state, spkts, ...)."
        )
    return missing


def find_column(df: pd.DataFrame, candidates: tuple[str, ...]) -> str | None:
    for c in candidates:
        if c in df.columns:
            return c
    return None


def read_csv_bytes(data: bytes) -> pd.DataFrame:
    """Parse uploaded CSV bytes with friendly error messages."""
    import io

    try:
        return pd.read_csv(io.BytesIO(data), low_memory=False)
    except pd.errors.EmptyDataError:
        raise DataValidationError("The file is empty. Upload a CSV that contains network traffic records.")
    except (pd.errors.ParserError, UnicodeDecodeError):
        raise DataValidationError("The file could not be read as a CSV. Save it as plain comma-separated text and try again.")
