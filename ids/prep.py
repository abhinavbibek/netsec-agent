# dedupe, group split, benign reference. run: python -m ids.prep
import json, os
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from ids import feats as F

OUT = "data/proc"
SEED = 42


def benign_ref(tr):
    b = tr[tr.y == "benign"]
    ref = {"n": int(len(b)), "num": {}, "cat": {}}
    qs = np.linspace(0, 1, 101)
    for c in F.NUM + F.DERIVED + F.FLAGCOLS:
        v = b[c].astype(float)
        ref["num"][c] = {"median": float(v.median()), "mean": float(v.mean()),
                         "p05": float(v.quantile(.05)), "p25": float(v.quantile(.25)),
                         "p75": float(v.quantile(.75)), "p95": float(v.quantile(.95)),
                         "q": [float(x) for x in v.quantile(qs)]}
    for c in F.CAT:
        ref["cat"][c] = {k: round(float(p), 5) for k, p in b[c].value_counts(normalize=True).head(12).items()}
    # ports are labels, not quantities
    ref["cat"]["dst_port"] = {str(k): round(float(p), 5) for k, p in b.dst_port.value_counts(normalize=True).head(40).items()}
    return ref


def main():
    os.makedirs(OUT, exist_ok=True)
    got = F.md5(F.RAW)
    assert got == F.MD5, f"csv md5 mismatch {got}"
    raw = F.load()
    print("raw", raw.shape)

    df = F.build(raw)
    df["y"] = F.label(raw).values
    df["y6"] = F.label(raw, merge=False).values
    df["subtype"] = raw.attack_type.values
    df["key"] = F.key(raw).values

    # identical vectors collapse to one row per label, n keeps the count
    n = df.groupby(["key", "y6"]).rid.transform("size")
    df["n"] = n.astype("int32")
    df = df.drop_duplicates(["key", "y6"]).reset_index(drop=True)
    print("unique", len(df))

    # split by vector hash so a duplicate can never sit in train and test
    g = df.groupby("key").y.agg(lambda s: s.mode().iat[0])
    tr_k, rest = train_test_split(g.index, test_size=.30, stratify=g.values, random_state=SEED)
    va_k, te_k = train_test_split(rest, test_size=.50, stratify=g.loc[rest].values, random_state=SEED)
    part = pd.Series("train", index=g.index)
    part[va_k], part[te_k] = "val", "test"
    df["split"] = df.key.map(part)

    meta = {"source": "kaggle netslabdemo/netslab-5g-oran-idd (Network_Dataset.csv)", "md5": got,
            "raw_rows": int(len(raw)), "unique_rows": int(len(df)), "seed": SEED,
            "features": F.FEATURES, "dropped": F.IDS, "merge": F.MERGE, "counts": {}}
    for s in ["train", "val", "test"]:
        d = df[df.split == s].drop(columns=["split"])
        d.to_parquet(f"{OUT}/{s}.parquet", index=False)
        meta["counts"][s] = d.y.value_counts().to_dict()
        print(s, len(d), meta["counts"][s])

    conflict = (df.groupby("key").y.nunique() > 1).sum()
    meta["conflicting_vectors"] = int(conflict)
    json.dump(benign_ref(df[df.split == "train"]), open(f"{OUT}/benign_ref.json", "w"))
    json.dump(meta, open(f"{OUT}/meta.json", "w"), indent=1)
    print("conflicting vectors", conflict)


if __name__ == "__main__":
    main()
