"""Create a set of different test CSVs in data/test_files/ for demos and viva.

    python generate_test_files.py
"""
import numpy as np
import pandas as pd

from core import config as C
from core import synthetic
from core.synthetic import generate

OUT = C.DATA_DIR / "test_files"
OUT.mkdir(parents=True, exist_ok=True)


def make(name, rows, ratio, mix=None, seed=1, **kw):
    """Generate one scenario file. `mix` is the share of each attack family."""
    if mix:
        synthetic._ATTACK_MIX = mix
    df = generate(rows, attack_ratio=ratio, seed=seed, **kw)
    return df


DEFAULT_MIX = dict(synthetic._ATTACK_MIX)
files = {}

files["01_normal_office_traffic.csv"] = make("", 3000, 0.03, DEFAULT_MIX, seed=11, with_ips=True)
files["02_ddos_attack_capture.csv"] = make("", 4000, 0.85, {"DoS": .70, "Generic": .20, "Reconnaissance": .10}, seed=12, with_ips=True)
files["03_port_scan_reconnaissance.csv"] = make("", 3000, 0.60, {"Reconnaissance": .80, "Analysis": .10, "Fuzzers": .10}, seed=13, with_ips=True)
files["04_web_exploit_campaign.csv"] = make("", 4000, 0.50, {"Exploits": .60, "Shellcode": .15, "Backdoor": .10, "Worms": .15}, seed=14, with_ips=True)
files["05_mixed_enterprise_day.csv"] = make("", 20000, 0.30, DEFAULT_MIX, seed=15, with_ips=True)

# no label column: like a real live capture, nobody knows the answer in advance
files["06_unlabeled_live_capture.csv"] = make("", 5000, 0.25, DEFAULT_MIX, seed=16, with_ips=True, with_labels=False)

# no IP columns: the detailed table falls back to protocol / service
files["07_no_ip_addresses.csv"] = make("", 4000, 0.40, DEFAULT_MIX, seed=17, with_ips=False)

# a few feature columns missing: the app fills them and shows a warning
files["08_incomplete_columns.csv"] = make("", 3000, 0.40, DEFAULT_MIX, seed=18, with_ips=True).drop(
    columns=["tcprtt", "synack", "ackdat", "sjit", "djit", "response_body_len"])

# scale test
files["09_large_dataset_100k.csv"] = make("", 100_000, 0.45, DEFAULT_MIX, seed=19, with_ips=True)

for name, df in files.items():
    df.to_csv(OUT / name, index=False)
    print(f"  {name:<38}{len(df):>9,} rows")

# an unrelated CSV, to show that the app rejects files that are not network traffic
rng = np.random.default_rng(0)
pd.DataFrame({"product": rng.choice(["pen", "book", "bag"], 200), "price": rng.integers(5, 90, 200),
              "city": rng.choice(["Chennai", "Delhi", "Pune"], 200)}).to_csv(OUT / "10_wrong_file_sales_data.csv", index=False)
print(f"  {'10_wrong_file_sales_data.csv':<38}{200:>9,} rows")
print(f"\nSaved in: {OUT}")
