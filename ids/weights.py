# class weights tried for the detector, scored on validation. run: python -m ids.weights
import json
import numpy as np
import pandas as pd
import lightgbm as lgb
from sklearn.metrics import f1_score
from ids import feats as F
from ids.train import PARAMS, CLASSES, PROC, RES, frame


def main():
    tr, va = (pd.read_parquet(f"{PROC}/{s}.parquet") for s in ["train", "val"])
    cats = {c: sorted(tr[c].astype(str).unique()) for c in F.CAT}
    Xtr, Xva = frame(tr, cats), frame(va, cats)
    n = tr.y.value_counts()
    out = {}
    for name, w in [("none", None), ("balanced", "balanced"),
                    ("sqrt", {c: float(np.sqrt(n.max() / n[c])) for c in CLASSES})]:
        m = lgb.LGBMClassifier(**{**PARAMS, "class_weight": w})
        m.fit(Xtr, tr.y, eval_set=[(Xva, va.y)], callbacks=[lgb.early_stopping(50, verbose=False)])
        p = m.predict(Xva)
        out[name] = {"val_macro_f1": round(f1_score(va.y, p, labels=CLASSES, average="macro"), 4),
                     "val_accuracy": round(float((p == va.y).mean()), 4),
                     "val_fpr": round(float((p[va.y == "benign"] != "benign").mean()), 4),
                     "trees": int(m.best_iteration_)}
        print(name, out[name])
    json.dump(out, open(f"{RES}/weights.json", "w"), indent=1)


if __name__ == "__main__":
    main()
