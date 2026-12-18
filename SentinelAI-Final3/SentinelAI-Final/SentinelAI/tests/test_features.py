"""Tests for explainability, severity scoring, threat analytics and presets."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np  # noqa: E402
import pytest  # noqa: E402

from core import explain, inference, model, threat  # noqa: E402
from core.preprocessing import prepare_features  # noqa: E402
from core.presets import PRESETS, FIELDS  # noqa: E402
from core.risk import severity_label, threat_level  # noqa: E402
from core.synthetic import generate  # noqa: E402


@pytest.fixture(scope="module")
def bundle():
    return model.train(generate(8_000, seed=1), source="test")


def test_contributions_add_up_to_model_probability(bundle):
    X, _ = prepare_features(generate(20, seed=2))
    for i in range(5):
        _, contrib, prob = explain.contributions(bundle["binary"], X.iloc[[i]])
        ref = bundle["binary"].predict_proba(X.iloc[[i]])[0][list(bundle["binary"].classes_).index(1)]
        assert prob == pytest.approx(ref, abs=1e-9)
        assert len(contrib) == 42


def test_severity_and_threat_levels():
    assert severity_label(90) == "Critical" and severity_label(72) == "High"
    assert severity_label(55) == "Medium" and severity_label(10) == "Low"
    assert threat_level(5) == "Low" and threat_level(50) == "Critical"


def test_result_has_severity_and_features(bundle):
    res = inference.run_detection(generate(800, seed=3, with_ips=True), bundle, "t.csv")
    t, s = res["table"], res["summary"]
    assert {"risk", "severity"} <= set(t.columns) and len(res["features"]) == 800
    assert (t.loc[t.prediction == "Normal", "severity"] == "-").all()
    assert sum(s["severity_counts"].values()) == s["attacks"]
    assert 0 <= s["threat_score"] <= 100


def test_threat_tables(bundle):
    t = inference.run_detection(generate(2_000, seed=4, with_ips=True), bundle, "t.csv")["table"]
    src = threat.top_sources(t, 5)
    assert len(src) <= 5 and src["attacks"].is_monotonic_decreasing
    assert threat.attack_rate_by(t, "proto")["rate"].between(0, 100).all()
    assert len(threat.most_dangerous(t, 3)) == 3


def test_single_record_checker(bundle):
    normal = explain.check_connection(bundle, {f: PRESETS["Normal web browsing"][f] for f in FIELDS})
    assert not normal["attack"] and normal["severity"] == "-"
    atk = explain.check_connection(bundle, {f: PRESETS["Exploit attempt"][f] for f in FIELDS})
    assert atk["attack"] and atk["severity"] != "-" and atk["category"] != "-"
    assert len(atk["rows"]) == 10 and np.isfinite(atk["prob"])


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))
