"""Severity scoring and plain-English feature names."""
from __future__ import annotations

# How dangerous each attack family is, as a multiplier on the model's confidence (0-1)
CATEGORY_WEIGHT = {
    "Worms": 1.0, "Backdoor": 1.0, "Shellcode": 1.0, "Exploits": 0.9, "DoS": 0.85,
    "Generic": 0.7, "Fuzzers": 0.6, "Reconnaissance": 0.5, "Analysis": 0.5,
}
DEFAULT_WEIGHT = 0.6

# record severity = confidence x category weight x 100
SEVERITY_ORDER = ["Critical", "High", "Medium", "Low"]
SEVERITY_MIN = {"Critical": 85, "High": 70, "Medium": 50, "Low": 0}
SEVERITY_COLOR = {"Critical": "#f43f5e", "High": "#f97316", "Medium": "#f59e0b", "Low": "#38bdf8"}

# file threat score = average severity over ALL records (normal traffic counts as 0)
THREAT_LEVELS = [("Critical", 45), ("High", 25), ("Moderate", 10), ("Low", 0)]


def severity_label(score: float) -> str:
    for name in SEVERITY_ORDER:
        if score >= SEVERITY_MIN[name]:
            return name
    return "Low"


def threat_level(score: float) -> str:
    for name, floor in THREAT_LEVELS:
        if score >= floor:
            return name
    return "Low"


FEATURE_LABELS = {
    "dur": "Connection duration", "proto": "Protocol", "service": "Service", "state": "Connection state",
    "spkts": "Packets sent", "dpkts": "Packets received", "sbytes": "Bytes sent", "dbytes": "Bytes received",
    "rate": "Packets per second", "sttl": "Source TTL", "dttl": "Destination TTL",
    "sload": "Source bits per second", "dload": "Destination bits per second",
    "sloss": "Source packets lost", "dloss": "Destination packets lost",
    "sinpkt": "Source inter-packet gap", "dinpkt": "Destination inter-packet gap",
    "sjit": "Source jitter", "djit": "Destination jitter", "swin": "Source TCP window", "stcpb": "Source TCP sequence",
    "dtcpb": "Destination TCP sequence", "dwin": "Destination TCP window", "tcprtt": "TCP round-trip time",
    "synack": "SYN to SYN-ACK time", "ackdat": "SYN-ACK to ACK time", "smean": "Mean sent packet size",
    "dmean": "Mean received packet size", "trans_depth": "HTTP transaction depth", "response_body_len": "HTTP response size",
    "ct_srv_src": "Same service + source (last 100)", "ct_state_ttl": "Same state + TTL range",
    "ct_dst_ltm": "Same destination (last 100)", "ct_src_dport_ltm": "Same source + dest port",
    "ct_dst_sport_ltm": "Same dest + source port", "ct_dst_src_ltm": "Same source + destination",
    "is_ftp_login": "FTP login", "ct_ftp_cmd": "FTP commands", "ct_flw_http_mthd": "HTTP methods",
    "ct_src_ltm": "Same source (last 100)", "ct_srv_dst": "Same service + destination",
    "is_sm_ips_ports": "Identical IPs and ports",
}
