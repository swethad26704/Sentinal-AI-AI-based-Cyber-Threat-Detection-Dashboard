# SentinelAI - AI-Based Cyber Threat Detection Dashboard

A Streamlit dashboard that classifies network traffic records as **Normal** or **Attack** with a
Random Forest, names the attack family (Generic, Exploits, Fuzzers, DoS, Reconnaissance, Analysis,
Backdoor, Shellcode, Worms), scores how severe it is, explains every decision and exports a CSV and a
PDF report. Built around the **UNSW-NB15** feature schema.

## Run it

1. Install **Python 3.10 or newer** from python.org (tick *Add Python to PATH*).
2. Unzip, then **open the folder that directly contains `app.py`** in VS Code (File > Open Folder).
3. Either double-click **`run.bat`** (Windows) / run `./run.sh` (macOS, Linux), or in the VS Code terminal:

   ```
   python -m pip install -r requirements.txt
   python -m streamlit run app.py
   ```

   Packages are installed once. Next time only the last line is needed.
4. The first launch trains the model (about 20 seconds). The browser opens at http://localhost:8501.

If anything fails, run `python check_setup.py`. It says exactly what is missing.

## Screens

| Screen | What it does |
| --- | --- |
| Home | Welcome page with live model statistics |
| Upload & Detect | Drag in a CSV; the file is checked before you run |
| Processing | Live progress while the file is read, preprocessed and classified |
| Results | KPI cards, traffic donut, distribution chart, attack categories, insights |
| Detailed results | Search, filter, rows per page, Previous / Next paging, severity per record |
| **Threat Intel** | Overall threat level, severity breakdown, top attacking and targeted IPs, attacks by protocol and service, most dangerous records |
| **Explain & Test** | Why any record was flagged (per-feature contribution bars) and a single-record checker with example scenarios |
| Reports | Download predictions (CSV) and an analysis report (PDF) |
| About | Technologies, dataset, model performance, most influential features |

## How the advanced parts work

* **Severity** = model confidence x how dangerous the attack family is (worms, backdoors and shellcode
  highest, reconnaissance lowest) -> Critical / High / Medium / Low. The file's **threat score** is the
  average severity over all records (normal traffic counts as 0).
* **Explanations** follow every tree's decision path from root to leaf and credit each change in attack
  probability to the feature that was split on, then average over the forest. The contributions add up
  exactly to the model's own probability (checked in the tests).

## Test files

`python generate_test_files.py` creates 10 different scenarios in `data/test_files/` (normal office
traffic, DDoS, port scan, web exploit campaign, mixed day, unlabeled capture, no IP columns, missing
columns, a 100,000-row file, and a wrong file that must be rejected). Some are already included.

## Using the real UNSW-NB15 dataset (recommended for submission)

Out of the box the model trains on **synthetic data that follows the UNSW-NB15 schema**, so the project
always runs. Accuracy shown in that mode describes the synthetic data, **not** the real dataset.

1. Put `UNSW_NB15_training-set.csv` and `UNSW_NB15_testing-set.csv` in the `data/` folder.
2. Run `python train_model.py`.

The Home and About pages and the PDF then show real figures. Your CSV needs the original
UNSW-NB15 header names. Extra columns (`id`, `srcip`, `dstip`, `label`, `attack_cat`) are allowed. If
`srcip` / `dstip` exist they are shown, otherwise protocol and service. If a `label` column exists the app
also reports its accuracy on your file. Missing feature columns are filled with training medians.

## Project structure

```
SentinelAI/
|-- app.py                   Streamlit entry point
|-- run.bat / run.sh         One-click launchers (create the environment, install, start)
|-- check_setup.py           Diagnoses setup problems
|-- requirements.txt         All packages
|-- train_model.py           Train / retrain the models
|-- generate_sample_data.py  Rebuild the demo CSV
|-- generate_test_files.py   Build the 10 test scenarios
|-- .streamlit/config.toml   Dark theme, 200 MB upload limit
|-- assets/                  styles.css, features.css (the whole visual design)
|-- core/                    Machine-learning engine (no Streamlit code)
|   |-- config.py            Paths, feature schema, branding (set DEVELOPER_EMAIL here)
|   |-- synthetic.py         UNSW-NB15-style data generator
|   |-- preprocessing.py     CSV -> model features, validation
|   |-- model.py             Training, saving, loading
|   |-- inference.py         Chunked prediction, severity scoring
|   |-- risk.py              Severity and threat-level rules, feature names
|   |-- explain.py           Per-record explanations, single-record checker
|   |-- threat.py            Attacker / target / protocol analytics
|   |-- compare.py           Four-algorithm comparison
|   |-- presets.py           Example connections
|   `-- reports.py           CSV + PDF export
|-- ui/                      Interface (views/ has one file per screen)
|-- data/sample/             UNSW_NB15_sample.csv
|-- data/test_files/         Demo scenarios
|-- models/                  Saved model (created on first run)
`-- tests/                   pip install pytest, then: python -m pytest tests
```

## Troubleshooting

* **`app.py` does not exist**: your terminal is in the wrong folder. Open the folder that contains
  `app.py` in VS Code, or `cd` into it.
* **`streamlit` is not recognised**: use `python -m streamlit run app.py`.
* **Port in use**: `python -m streamlit run app.py --server.port 8502`.
* **Model broken after upgrading scikit-learn**: delete `models/sentinel_rf.joblib` and restart.
* **Fonts look different offline**: Inter is loaded from Google Fonts, with Segoe UI as the fallback.
* Set the Contact e-mail in `core/config.py` (`DEVELOPER_EMAIL`).
