"""Regenerate the demo CSV used by the 'Use sample file' button.

    python generate_sample_data.py [rows]
"""
import sys

from core.config import SAMPLE_PATH
from core.synthetic import generate

if __name__ == "__main__":
    rows = int(sys.argv[1]) if len(sys.argv) > 1 else 5_000
    SAMPLE_PATH.parent.mkdir(parents=True, exist_ok=True)
    generate(rows, seed=2026, with_ips=True).to_csv(SAMPLE_PATH, index=False)
    print(f"Wrote {rows:,} rows to {SAMPLE_PATH}")
