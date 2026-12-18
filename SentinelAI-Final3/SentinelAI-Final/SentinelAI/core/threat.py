"""Threat-intelligence aggregates computed from a result table."""
from __future__ import annotations

import pandas as pd


def _by_ip(table: pd.DataFrame, col: str, n: int) -> pd.DataFrame:
    atk = table[table["prediction"] == "Attack"]
    if atk.empty:
        return pd.DataFrame(columns=["ip", "attacks", "total", "avg_risk", "top_category"])
    agg = atk.groupby(col).agg(attacks=("id", "size"), avg_risk=("risk", "mean"))
    cat = atk.groupby([col, "category"]).size().rename("n").reset_index().sort_values("n", ascending=False)
    agg["top_category"] = cat.drop_duplicates(col).set_index(col)["category"]
    agg["total"] = table.groupby(col).size().reindex(agg.index)
    agg = agg.sort_values(["attacks", "avg_risk"], ascending=False).head(n).reset_index().rename(columns={col: "ip"})
    return agg[["ip", "attacks", "total", "avg_risk", "top_category"]]


def top_sources(table: pd.DataFrame, n: int = 8) -> pd.DataFrame:
    return _by_ip(table, "source_ip", n)


def top_targets(table: pd.DataFrame, n: int = 8) -> pd.DataFrame:
    return _by_ip(table, "destination_ip", n)


def attack_rate_by(table: pd.DataFrame, col: str, n: int = 8) -> pd.DataFrame:
    g = table.groupby(col).agg(total=("id", "size"), attacks=("prediction", lambda s: int((s == "Attack").sum())))
    g["rate"] = 100 * g["attacks"] / g["total"]
    return g.sort_values("attacks", ascending=False).head(n).reset_index().rename(columns={col: "name"})


def most_dangerous(table: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    return table[table["prediction"] == "Attack"].sort_values(["risk", "confidence"], ascending=False).head(n)
