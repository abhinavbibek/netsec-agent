# how often a one-class conformal set is right, per class. run: python -m eval.single
import json
import numpy as np
import pandas as pd
import lightgbm as lgb
from ids import feats as F


def main():
    m = json.load(open("models/meta.json"))
    C, q = m["classes"], m["qhat"]
    b = lgb.Booster(model_file="models/lgbm.txt")
    out = {}
    for s in ["val", "test"]:
        d = pd.read_parquet(f"data/proc/{s}.parquet")
        x = d[m["features"]].copy()
        for c in F.CAT:
            x[c] = pd.Categorical(x[c], categories=m["cats"][c])
        p = b.predict(x)
        size = (p >= 1 - np.array([q[c] for c in C])).sum(1)
        pred = np.array(C)[p.argmax(1)]
        ok = pred == d.y.values
        one = size == 1
        t = pd.DataFrame({"pred": pred[one], "ok": ok[one]}).groupby("pred").ok.agg(["mean", "size"])
        out[s] = {"singleton_share": round(float(one.mean()), 4), "singleton_precision": round(float(ok[one].mean()), 4),
                  "other_accuracy": round(float(ok[~one].mean()), 4),
                  "per_class": {k: {"precision": round(float(r["mean"]), 4), "rows": int(r["size"])} for k, r in t.iterrows()}}
    json.dump(out, open("results/detector/singleton.json", "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
