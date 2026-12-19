import hashlib
import numpy as np
import pandas as pd

RAW = "data/raw/Network_Dataset.csv"
MD5 = "68d0a0c964a1134aca5bd1a287170315"

# identifiers and labels never reach the model
IDS = ["uid", "src_ip", "dst_ip", "src_port"]
LABELS = ["attack_category", "attack_type", "traffic_type"]

NUM = ["duration", "src_bytes", "dst_bytes", "missed_bytes", "src_pkts", "src_ip_bytes",
       "dst_pkts", "dst_ip_bytes", "http_trans_depth", "files_total_bytes", "is_GET_mthd",
       "http_status_error", "is_file_transfered", "dst_port", "ip_proto"]
CAT = ["proto", "service", "conn_state"]

# zeek history letters: upper = originator (o_), lower = responder (r_)
NAMES = {"s": "syn", "h": "synack", "a": "ack", "d": "data", "f": "fin", "r": "rst",
         "t": "retx", "w": "zwin", "c": "badsum", "i": "odd", "q": "multi", "g": "gap"}
FLAGS = [c for k in NAMES for c in (k.upper(), k)] + ["^"]
FLAGCOLS = ["flipped" if c == "^" else ("o_" if c.isupper() else "r_") + NAMES[c.lower()]
            for c in FLAGS]
DERIVED = ["src_bpp", "dst_bpp", "pkt_ratio", "byte_ratio", "hist_len"]

FEATURES = NUM + CAT + DERIVED + FLAGCOLS

# dos and ddos share every subtype; one flow can't show how many sources there are
MERGE = {"ddos": "dos"}


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def load(path=RAW):
    df = pd.read_csv(path, low_memory=False)
    df.insert(0, "rid", ["r%07d" % i for i in range(len(df))])
    df["history"] = df["history"].fillna("-").astype(str)
    return df


def build(df):
    out = df[["rid"] + NUM + CAT + ["history"]].copy()
    sp, dp = df.src_pkts.clip(lower=1), df.dst_pkts.clip(lower=1)
    out["src_bpp"] = df.src_ip_bytes / sp
    out["dst_bpp"] = df.dst_ip_bytes / dp
    out["pkt_ratio"] = df.dst_pkts / sp
    out["byte_ratio"] = df.dst_bytes / (df.src_bytes + 1)
    out["hist_len"] = df.history.str.len()
    for c, col in zip(FLAGS, FLAGCOLS):
        out[col] = df.history.str.count("\\^" if c == "^" else c).astype("int16")
    return out


def label(df, merge=True):
    y = df.attack_category.str.lower()
    return y.replace(MERGE) if merge else y


def key(df):
    # one hash per distinct raw feature vector, used to keep duplicates in one split
    raw = [c for c in df.columns if c not in IDS + LABELS + ["rid"]]
    return pd.util.hash_pandas_object(df[raw], index=False).astype(np.uint64)
