"""Train (or retrain) the SentinelAI Random Forest models.

    python train_model.py

If data/UNSW_NB15_training-set.csv exists (and optionally UNSW_NB15_testing-set.csv)
the real UNSW-NB15 dataset is used. Otherwise a synthetic dataset with the same
schema is generated so the project still runs.
"""
from core import config as C
from core.model import train_and_save


def main() -> None:
    real = C.REAL_TRAIN_PATH.exists()
    print("Dataset :", "UNSW-NB15 (real)" if real else "synthetic, UNSW-NB15 schema (place the real CSVs in data/ to use them)")
    print("Training... this can take a minute on the full dataset.")
    m = train_and_save()["metrics"]
    print(f"Done in {m['train_seconds']} s")
    print(f"  Accuracy  : {m['accuracy'] * 100:.2f}%")
    print(f"  Precision : {m['precision'] * 100:.2f}%")
    print(f"  Recall    : {m['recall'] * 100:.2f}%")
    print(f"  F1 score  : {m['f1'] * 100:.2f}%")
    print(f"Saved to {C.MODEL_PATH}")


if __name__ == "__main__":
    main()
