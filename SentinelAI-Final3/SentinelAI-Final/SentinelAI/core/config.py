"""Central configuration for SentinelAI: paths, feature schema and branding."""
from pathlib import Path

# ----------------------------------------------------------------------------
# Branding
# ----------------------------------------------------------------------------
APP_NAME = "SentinelAI"
APP_TAGLINE = "AI-Based Cyber Threat Detection Dashboard"
DEVELOPER_EMAIL = "your.email@example.com"  # <- change this to your own e-mail

# ----------------------------------------------------------------------------
# Paths
# ----------------------------------------------------------------------------
ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"
DATA_DIR = ROOT / "data"
MODELS_DIR = ROOT / "models"
SAMPLE_PATH = DATA_DIR / "sample" / "UNSW_NB15_sample.csv"
MODEL_PATH = MODELS_DIR / "sentinel_rf.joblib"
METRICS_PATH = MODELS_DIR / "metrics.json"

# Optional: drop the official UNSW-NB15 CSVs here to train on the real dataset
REAL_TRAIN_PATH = DATA_DIR / "UNSW_NB15_training-set.csv"
REAL_TEST_PATH = DATA_DIR / "UNSW_NB15_testing-set.csv"

# ----------------------------------------------------------------------------
# UNSW-NB15 feature schema (42 model features)
# ----------------------------------------------------------------------------
CATEGORICAL = ["proto", "service", "state"]
NUMERIC = [
    "dur", "spkts", "dpkts", "sbytes", "dbytes", "rate", "sttl", "dttl",
    "sload", "dload", "sloss", "dloss", "sinpkt", "dinpkt", "sjit", "djit",
    "swin", "stcpb", "dtcpb", "dwin", "tcprtt", "synack", "ackdat", "smean",
    "dmean", "trans_depth", "response_body_len", "ct_srv_src", "ct_state_ttl",
    "ct_dst_ltm", "ct_src_dport_ltm", "ct_dst_sport_ltm", "ct_dst_src_ltm",
    "is_ftp_login", "ct_ftp_cmd", "ct_flw_http_mthd", "ct_src_ltm",
    "ct_srv_dst", "is_sm_ips_ports",
]
FEATURES = CATEGORICAL + NUMERIC

LABEL_COL = "label"
CATEGORY_COL = "attack_cat"
SRC_IP_COLS = ("srcip", "src_ip", "source_ip", "source ip")
DST_IP_COLS = ("dstip", "dst_ip", "destination_ip", "destination ip")

ATTACK_CATEGORIES = [
    "Generic", "Exploits", "Fuzzers", "DoS", "Reconnaissance",
    "Analysis", "Backdoor", "Shellcode", "Worms",
]

# A file must contain at least this share of the model features to be accepted
MIN_FEATURE_COVERAGE = 0.5
MAX_UPLOAD_MB = 200
