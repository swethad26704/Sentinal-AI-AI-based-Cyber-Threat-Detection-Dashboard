"""Synthetic UNSW-NB15-style traffic generator.

Used ONLY so the project runs out-of-the-box (demo sample file + fallback
training data). For real results, place the official UNSW-NB15 CSV files in
the ``data/`` folder and run ``python train_model.py``.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .config import ATTACK_CATEGORIES, FEATURES

# proto / service / state mixes and behaviour profile for every traffic class
# keys: proto, service, state -> {value: weight};  others are numeric knobs
_P = {
    "Normal": dict(
        proto={"tcp": .62, "udp": .33, "icmp": .05},
        service={"-": .35, "http": .22, "dns": .25, "smtp": .06, "ssh": .04, "ftp-data": .05, "pop3": .03},
        state={"FIN": .55, "CON": .20, "INT": .20, "REQ": .05},
        dur=(-2.2, 2.0), pk=(1.7, 1.0), dp_ratio=(0.0, .5), sm=(4.5, .6), dm=(5.4, .8),
        sttl={31: .25, 62: .2, 252: .1, 254: .2, 29: .25}, dttl={29: .4, 252: .2, 60: .1, 254: .3},
        loss=.01, ct=6, cst={0: .35, 1: .55, 2: .1}, jit=1.0),
    "Generic": dict(
        proto={"udp": .96, "tcp": .04}, service={"dns": .97, "-": .03}, state={"INT": .98, "FIN": .02},
        dur=(-6.2, 1.2), pk=(.7, .3), dp_ratio=(-.1, .2), sm=(4.3, .25), dm=(5.0, .3),
        sttl={254: .9, 31: .1}, dttl={60: .5, 252: .5}, loss=0., ct=30, cst={2: .95, 0: .05}, jit=.1),
    "Exploits": dict(
        proto={"tcp": .93, "udp": .07}, service={"-": .6, "http": .25, "ftp": .05, "smtp": .1},
        state={"FIN": .62, "CON": .25, "INT": .13},
        dur=(-1.2, 1.7), pk=(2.6, .9), dp_ratio=(.2, .6), sm=(4.7, .8), dm=(6.0, 1.0),
        sttl={31: .8, 62: .1, 254: .1}, dttl={29: .75, 252: .25}, loss=.05, ct=12, cst={1: .7, 2: .2, 0: .1}, jit=3.0),
    "Fuzzers": dict(
        proto={"tcp": .85, "udp": .15}, service={"-": .55, "http": .2, "ftp": .15, "ssh": .1},
        state={"FIN": .5, "INT": .3, "RST": .2},
        dur=(-1.7, 1.5), pk=(2.2, .8), dp_ratio=(-.1, .6), sm=(4.8, .7), dm=(5.3, 1.0),
        sttl={62: .55, 254: .35, 31: .1}, dttl={252: .55, 60: .4, 29: .05}, loss=.08, ct=9, cst={1: .5, 2: .3, 0: .2}, jit=5.0),
    "DoS": dict(
        proto={"tcp": .8, "udp": .15, "icmp": .05}, service={"-": .75, "http": .2, "dns": .05},
        state={"INT": .45, "FIN": .4, "CON": .15},
        dur=(-2.5, 1.5), pk=(2.4, .9), dp_ratio=(-.6, .6), sm=(4.9, .6), dm=(4.4, .9),
        sttl={254: .55, 62: .35, 31: .1}, dttl={252: .5, 60: .3, 0: .2}, loss=.1, ct=22, cst={1: .35, 2: .55, 0: .1}, jit=3.5),
    "Reconnaissance": dict(
        proto={"tcp": .55, "udp": .35, "icmp": .1}, service={"-": .8, "dns": .15, "http": .05},
        state={"INT": .5, "FIN": .3, "CON": .2},
        dur=(-3.2, 1.5), pk=(1.0, .5), dp_ratio=(-.5, .5), sm=(4.2, .4), dm=(4.6, .8),
        sttl={254: .6, 62: .3, 31: .1}, dttl={252: .6, 60: .3, 0: .1}, loss=.02, ct=18, cst={2: .6, 1: .3, 0: .1}, jit=.6),
    "Analysis": dict(
        proto={"tcp": .8, "udp": .1, "icmp": .1}, service={"-": .55, "http": .35, "ftp": .1},
        state={"FIN": .45, "INT": .3, "CON": .25},
        dur=(-2.0, 1.6), pk=(1.6, .8), dp_ratio=(.1, .5), sm=(4.6, .6), dm=(5.2, .9),
        sttl={254: .5, 62: .3, 31: .2}, dttl={252: .4, 29: .3, 60: .3}, loss=.02, ct=8, cst={0: .4, 1: .4, 2: .2}, jit=1.5),
    "Backdoor": dict(
        proto={"tcp": .92, "udp": .08}, service={"-": .65, "http": .2, "ssh": .15},
        state={"FIN": .6, "CON": .2, "INT": .2},
        dur=(-1.8, 1.4), pk=(2.0, .8), dp_ratio=(.0, .5), sm=(4.5, .7), dm=(5.0, .9),
        sttl={254: .8, 62: .2}, dttl={252: .85, 60: .15}, loss=.03, ct=15, cst={1: .4, 2: .5, 0: .1}, jit=2.0),
    "Shellcode": dict(
        proto={"tcp": .9, "udp": .1}, service={"-": .8, "http": .2},
        state={"FIN": .55, "INT": .3, "CON": .15},
        dur=(-2.3, 1.3), pk=(1.9, .6), dp_ratio=(.1, .5), sm=(5.2, .5), dm=(5.5, .8),
        sttl={62: .85, 254: .15}, dttl={252: .8, 60: .2}, loss=.03, ct=7, cst={1: .5, 2: .3, 0: .2}, jit=2.5),
    "Worms": dict(
        proto={"tcp": .95, "udp": .05}, service={"http": .6, "-": .4},
        state={"FIN": .7, "CON": .3},
        dur=(-.8, 1.3), pk=(2.8, .7), dp_ratio=(.3, .5), sm=(4.9, .6), dm=(6.2, .8),
        sttl={31: .6, 254: .3, 62: .1}, dttl={29: .7, 252: .3}, loss=.04, ct=6, cst={1: .8, 2: .1, 0: .1}, jit=4.0),
}

_ATTACK_MIX = {"Generic": .29, "Exploits": .28, "Fuzzers": .15, "DoS": .08, "Reconnaissance": .09,
               "Analysis": .03, "Backdoor": .03, "Shellcode": .03, "Worms": .02}


def _choice(rng, weights: dict, n):
    keys = list(weights)
    p = np.array(list(weights.values()), dtype=float)
    return rng.choice(keys, size=n, p=p / p.sum())


def _draw(rng, cat: str, n: int) -> pd.DataFrame:
    """Draw ``n`` flow records that look like traffic class ``cat``."""
    p = _P[cat]
    proto = _choice(rng, p["proto"], n)
    is_tcp = proto == "tcp"
    dur = np.exp(rng.normal(*p["dur"], n)).clip(1e-6, 60)
    spkts = np.maximum(1, np.exp(rng.normal(*p["pk"], n))).astype(int)
    dpkts = np.maximum(0, np.round(spkts * np.exp(rng.normal(*p["dp_ratio"], n)))).astype(int)
    smean = np.exp(rng.normal(*p["sm"], n)).clip(28, 1500)
    dmean = np.where(dpkts > 0, np.exp(rng.normal(*p["dm"], n)).clip(28, 1500), 0)
    sbytes, dbytes = (spkts * smean).astype(int), (dpkts * dmean).astype(int)
    service = _choice(rng, p["service"], n)
    http = service == "http"
    tcprtt = np.where(is_tcp, np.exp(rng.normal(-5.2, .9, n)), 0)
    ct = lambda s=1.0: np.clip(rng.poisson(p["ct"] * s, n) + 1, 1, 60)

    df = pd.DataFrame({
        "proto": proto, "service": service, "state": _choice(rng, p["state"], n),
        "dur": dur, "spkts": spkts, "dpkts": dpkts, "sbytes": sbytes, "dbytes": dbytes,
        "rate": ((spkts + dpkts - 1).clip(0) / dur).clip(0, 1e6),
        "sttl": _choice(rng, p["sttl"], n).astype(int), "dttl": _choice(rng, p["dttl"], n).astype(int),
        "sload": sbytes * 8 / dur, "dload": dbytes * 8 / dur,
        "sloss": rng.binomial(spkts, p["loss"]), "dloss": rng.binomial(dpkts, p["loss"]),
        "sinpkt": dur * 1000 / spkts, "dinpkt": np.where(dpkts > 0, dur * 1000 / dpkts.clip(1), 0),
        "sjit": np.exp(rng.normal(np.log(p["jit"] + .05), 1.0, n)) * 10,
        "djit": np.exp(rng.normal(np.log(p["jit"] + .05), 1.1, n)) * 8,
        "swin": np.where(is_tcp, rng.choice([255, 0], n, p=[.8, .2]), 0),
        "stcpb": np.where(is_tcp, rng.integers(1e8, 4e9, n), 0),
        "dtcpb": np.where(is_tcp, rng.integers(1e8, 4e9, n), 0),
        "dwin": np.where(is_tcp, rng.choice([255, 0], n, p=[.8, .2]), 0),
        "tcprtt": tcprtt, "synack": tcprtt * .4, "ackdat": tcprtt * .6,
        "smean": smean.astype(int), "dmean": dmean.astype(int),
        "trans_depth": np.where(http, rng.integers(1, 4, n), 0),
        "response_body_len": np.where(http, rng.poisson(900, n), 0),
        "ct_srv_src": ct(), "ct_state_ttl": _choice(rng, p["cst"], n).astype(int),
        "ct_dst_ltm": ct(.8), "ct_src_dport_ltm": ct(.6), "ct_dst_sport_ltm": ct(.4),
        "ct_dst_src_ltm": ct(.7), "is_ftp_login": (service == "ftp").astype(int) * rng.integers(0, 2, n),
        "ct_ftp_cmd": (service == "ftp").astype(int) * rng.integers(0, 3, n),
        "ct_flw_http_mthd": np.where(http, rng.integers(1, 5, n), 0),
        "ct_src_ltm": ct(.9), "ct_srv_dst": ct(), "is_sm_ips_ports": rng.choice([0, 1], n, p=[.99, .01]),
    })
    return df


_INTERNAL = [f"192.168.{a}.{b}" for a in (1, 10) for b in range(2, 40)] + [f"10.0.{a}.{b}" for a in (0, 1) for b in range(2, 30)]
_EXTERNAL = ["8.8.8.8", "8.8.4.4", "172.16.0.1", "172.16.0.3", "172.16.0.5", "172.16.0.8", "1.1.1.1", "203.0.113.7", "198.51.100.23"]
_ATTACKERS = [f"175.45.176.{i}" for i in range(1, 12)] + [f"149.171.126.{i}" for i in range(1, 8)]


def generate(n: int = 40_000, attack_ratio: float = 0.5, seed: int = 42,
             overlap: float = 0.07, with_ips: bool = False, with_labels: bool = True) -> pd.DataFrame:
    """Return ``n`` synthetic flow records following the UNSW-NB15 schema."""
    rng = np.random.default_rng(seed)
    is_attack = rng.random(n) < attack_ratio
    cats = np.array(["Normal"] * n, dtype=object)
    mix = pd.Series(_ATTACK_MIX)
    cats[is_attack] = rng.choice(mix.index.to_numpy(), size=int(is_attack.sum()), p=(mix / mix.sum()).to_numpy())

    # a few rows behave like another class -> realistic, imperfect separability
    src = cats.copy()
    flip = rng.random(n) < overlap
    src[flip] = rng.choice(["Normal"] + ATTACK_CATEGORIES, size=int(flip.sum()))

    parts = []
    for cat in set(src):
        idx = np.flatnonzero(src == cat)
        part = _draw(rng, cat, len(idx))[FEATURES]
        part.index = idx
        parts.append(part)
    out = pd.concat(parts).sort_index()

    if with_ips:
        att = cats != "Normal"
        s = rng.choice(_INTERNAL + _EXTERNAL, n)
        s[att] = rng.choice(_ATTACKERS + _EXTERNAL[:3], int(att.sum()))
        d = rng.choice(_INTERNAL + _EXTERNAL, n)
        out.insert(0, "srcip", s)
        out.insert(1, "dstip", d)
    out.insert(0, "id", np.arange(1, n + 1))
    if with_labels:
        out["attack_cat"] = cats
        out["label"] = (cats != "Normal").astype(int)
    return out


def ensure_sample_file():
    """Create the demo CSV on first use (it ships with the project, this is only a safety net)."""
    from .config import SAMPLE_PATH

    if not SAMPLE_PATH.exists():
        SAMPLE_PATH.parent.mkdir(parents=True, exist_ok=True)
        generate(5_000, seed=2026, with_ips=True).to_csv(SAMPLE_PATH, index=False)
    return SAMPLE_PATH
