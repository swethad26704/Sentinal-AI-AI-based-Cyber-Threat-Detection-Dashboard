"""Run with:  python -m pytest tests   (or simply: python tests/test_pipeline.py)"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pytest  # noqa: E402

from core import inference, model, reports  # noqa: E402
from core.preprocessing import DataValidationError  # noqa: E402
from core.synthetic import generate  # noqa: E402


@pytest.fixture(scope="module")
def bundle():
    return model.train(generate(8_000, seed=1), source="test")


def test_model_beats_chance(bundle):
    assert bundle["metrics"]["accuracy"] > 0.85


def test_detection_summary(bundle):
    res = inference.run_detection(generate(1_500, seed=5, with_ips=True), bundle, "t.csv")
    s, t = res["summary"], res["table"]
    assert s["total"] == len(t) == 1_500
    assert s["normal"] + s["attacks"] == s["total"]
    assert set(t["prediction"]) <= {"Normal", "Attack"}
    assert (t.loc[t["prediction"] == "Normal", "category"] == "-").all()
    assert s["has_ips"] and s["file_accuracy"] > 0.8


def test_missing_columns_are_tolerated(bundle):
    df = generate(300, seed=6, with_labels=False).drop(columns=["dur", "tcprtt"])
    res = inference.run_detection(df, bundle, "t.csv")
    assert res["summary"]["missing_features"] == ["dur", "tcprtt"]


def test_wrong_file_is_rejected(bundle):
    with pytest.raises(DataValidationError):
        inference.run_detection(generate(50, seed=7)[["id", "label"]], bundle, "bad.csv")


def test_exports(bundle):
    res = inference.run_detection(generate(500, seed=8), bundle, "t.csv")
    assert reports.predictions_csv(res["table"]).startswith(b"Record,")
    assert reports.build_pdf(res["summary"], bundle["metrics"])[:4] == b"%PDF"


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))
