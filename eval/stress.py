# does the detector lean on testbed details, and what happens with an attack it never saw. run: python -m eval.stress
import json
import pandas as pd
import lightgbm as lgb
from sklearn.metrics import accuracy_score, f1_score
from ids import feats as F
from ids.train import PARAMS

SUBTYPES = ["slowloris", "http_flood", "xss", "sql_injection", "dir_bruteforce", "ssh", "ftp",
            "os_fingerprinting", "portscan_udp", "icmp", "udp", "syn"]


def main():
    tr, va, te = (pd.read_parquet(f"data/proc/{s}.parquet") for s in ["train", "val", "test"])
    cats = {c: sorted(tr[c].astype(str).unique()) for c in F.CAT}
    # fewer trees than the real model, it is only a comparison
    p = {**PARAMS, "n_estimators": 400}

    def X(df, cols):
        x = df[cols].copy()
        for c in F.CAT:
            if c in cols:
                x[c] = pd.Categorical(x[c], categories=cats[c])
        return x

    def fit(cols, a=tr, b=va):
        m = lgb.LGBMClassifier(**p)
        m.fit(X(a, cols), a.y, eval_set=[(X(b, cols), b.y)], callbacks=[lgb.early_stopping(30, verbose=False)])
        return m

    out = {"feature_sets": {}, "unseen": {}}
    ctx = ["dst_port", "ip_proto", "proto", "service", "conn_state"]
    sets = {"all": F.FEATURES, "context only": ctx,
            "no port/proto/service": [c for c in F.FEATURES if c not in ctx[:4]]}
    ben = te.y.values == "benign"
    for name, cols in sets.items():
        pr = fit(cols).predict(X(te, cols))
        out["feature_sets"][name] = {"accuracy": round(accuracy_score(te.y, pr), 4),
                                     "f1_macro": round(f1_score(te.y, pr, average="macro"), 4),
                                     "fpr": round(float((pr[ben] != "benign").mean()), 4)}
        print(name, out["feature_sets"][name], flush=True)

    # leave one subtype out of train and val, then score its test rows
    for s in SUBTYPES:
        t = te[te.subtype == s]
        pr = pd.Series(fit(F.FEATURES, tr[tr.subtype != s], va[va.subtype != s]).predict(X(t, F.FEATURES)))
        out["unseen"][s] = {"rows": len(t), "family": t.y.iat[0],
                            "flagged_attack": round(float((pr != "benign").mean()), 3),
                            "right_family": round(float((pr == t.y.iat[0]).mean()), 3)}
        print(s, out["unseen"][s], flush=True)
    json.dump(out, open("results/detector/stress.json", "w"), indent=1)


if __name__ == "__main__":
    main()
