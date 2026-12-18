"""Ready-made example connections for the single-record checker."""

FIELDS = ["proto", "service", "state", "dur", "spkts", "dpkts", "sbytes", "dbytes", "sttl", "dttl",
          "ct_srv_src", "ct_dst_ltm", "ct_state_ttl"]

PRESETS = {
    "Normal web browsing": dict(proto="tcp", service="http", state="FIN", dur=0.35, spkts=12, dpkts=14, sbytes=900,
                                dbytes=12000, sttl=31, dttl=29, ct_srv_src=3, ct_dst_ltm=2, ct_state_ttl=1),
    "DoS flood": dict(proto="tcp", service="-", state="INT", dur=0.05, spkts=40, dpkts=0, sbytes=2000,
                      dbytes=0, sttl=254, dttl=0, ct_srv_src=28, ct_dst_ltm=30, ct_state_ttl=2),
    "Port scan": dict(proto="tcp", service="-", state="INT", dur=0.0005, spkts=2, dpkts=0, sbytes=120,
                      dbytes=0, sttl=254, dttl=0, ct_srv_src=20, ct_dst_ltm=18, ct_state_ttl=2),
    "Exploit attempt": dict(proto="tcp", service="http", state="FIN", dur=1.2, spkts=14, dpkts=20, sbytes=2200,
                            dbytes=25000, sttl=31, dttl=29, ct_srv_src=12, ct_dst_ltm=10, ct_state_ttl=1),
    "DNS-based attack": dict(proto="udp", service="dns", state="INT", dur=0.0002, spkts=2, dpkts=2, sbytes=146,
                             dbytes=300, sttl=254, dttl=60, ct_srv_src=30, ct_dst_ltm=30, ct_state_ttl=2),
}
OPTIONS = {"proto": ["tcp", "udp", "icmp"], "service": ["-", "http", "dns", "ftp", "smtp", "ssh"],
           "state": ["FIN", "INT", "CON", "REQ", "RST"]}


def derive(row: dict) -> dict:
    """Fill in the fields UNSW-NB15 itself computes from the ones the user types."""
    r = dict(row)
    dur = max(float(r["dur"]), 1e-6)
    sp, dp = max(float(r["spkts"]), 1.0), float(r["dpkts"])
    r["smean"] = r["sbytes"] / sp
    r["dmean"] = r["dbytes"] / dp if dp > 0 else 0
    r["rate"] = (sp + dp - 1) / dur
    r["sload"], r["dload"] = r["sbytes"] * 8 / dur, r["dbytes"] * 8 / dur
    r["sinpkt"], r["dinpkt"] = dur * 1000 / sp, (dur * 1000 / dp if dp > 0 else 0)
    for name in ("ct_srv_dst", "ct_src_ltm", "ct_dst_src_ltm", "ct_src_dport_ltm", "ct_dst_sport_ltm"):
        r[name] = r["ct_dst_ltm"]
    r["ct_srv_dst"] = r["ct_srv_src"]
    if r["proto"] != "tcp":
        r["swin"] = r["dwin"] = 0
    return r
