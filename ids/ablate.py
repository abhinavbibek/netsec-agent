# how much do leakage and label choices move the scores. run: python -m ids.ablate
import json, warnings
import numpy as np
import pandas as pd
import lightgbm as lgb
from sklearn.model_selection import train_test_split
from ids import feats as F
from ids.train import PARAMS, metrics

warnings.filterwarnings("ignore")
P = dict(PARAMS, n_estimators=430)   # fixed at the main model's early-stopping point


def fit_eval(tr, te, feats, ycol, cats_cols):
    def fr(d):
        X = d[feats].copy()
        for c in cats_cols:
            X[c] = pd.Categorical(X[c].astype(str), categories=sorted(tr[c].astype(str).unique()))
        return X
    m = lgb.LGBMClassifier(**P).fit(fr(tr), tr[ycol])
    classes = sorted(tr[ycol].unique())
    r = metrics(te[ycol].values, m.predict(fr(te)), classes)
    return {k: round(r[k], 4) for k in ["accuracy", "f1_macro", "fpr"]} | {
        "per_class_f1": {c: round(v["f1"], 4) for c, v in r["per_class"].items()}, "n_test": len(te)}


def main():
    out = {}
    tr, te = pd.read_parquet("data/proc/train.parquet"), pd.read_parquet("data/proc/test.parquet")
    out["ours: dedup + group split, 5 classes"] = fit_eval(tr, te, F.FEATURES, "y", F.CAT)
    out["6 classes (dos and ddos separate)"] = fit_eval(tr, te, F.FEATURES, "y6", F.CAT)

    raw = F.load()
    df = F.build(raw)
    df["y"] = F.label(raw).values
    df["src_ip"], df["dst_ip"] = raw.src_ip.values, raw.dst_ip.values
    # naive: random rows, duplicates kept, same 85/15 proportion as train+val/test
    a, b = train_test_split(df, test_size=.15, stratify=df.y, random_state=42)
    a = a.sample(len(tr), random_state=42) if len(a) > len(tr) else a
    out["naive random row split (duplicates kept)"] = fit_eval(a, b, F.FEATURES, "y", F.CAT)

    # ip leakage on our split: join ips back by rid
    ips = raw.set_index("rid")[["src_ip", "dst_ip"]]
    tr2, te2 = tr.join(ips, on="rid"), te.join(ips, on="rid")
    out["ours + src/dst ip as features"] = fit_eval(tr2, te2, F.FEATURES + ["src_ip", "dst_ip"], "y", F.CAT + ["src_ip", "dst_ip"])

    dup = b.merge(a[F.FEATURES].drop_duplicates(), on=F.FEATURES, how="inner")
    out["naive split: share of test rows with an identical train row"] = round(len(dup) / len(b), 4)
    json.dump(out, open("results/detector/ablation.json", "w"), indent=1)
    for k, v in out.items():
        print(k, v if not isinstance(v, dict) else {x: v[x] for x in ["accuracy", "f1_macro", "fpr"]})


if __name__ == "__main__":
    main()
