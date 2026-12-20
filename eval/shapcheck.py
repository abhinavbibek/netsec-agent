# pred_contrib against shap.TreeExplainer on 300 test rows. run: python -m eval.shapcheck
import json
import numpy as np
import pandas as pd
import lightgbm as lgb
import shap
from ids import feats as F


def main(n=300):
    m = json.load(open("models/meta.json"))
    b = lgb.Booster(model_file="models/lgbm.txt")
    d = pd.read_parquet("data/proc/test.parquet").sample(n, random_state=42)
    x = d[m["features"]].copy()
    for c in F.CAT:
        x[c] = pd.Categorical(x[c], categories=m["cats"][c])
    k, nf = len(m["classes"]), len(m["features"])
    ours = b.predict(x, pred_contrib=True).reshape(n, k, nf + 1)[:, :, :nf]
    sv = np.asarray(shap.TreeExplainer(b).shap_values(x))
    if sv.shape != ours.shape:
        sv = sv.transpose(1, 0, 2) if sv.shape[0] == k else sv.transpose(0, 2, 1)
    top = lambda a: np.argsort(-np.abs(a), axis=-1)[..., :5]
    out = {"rows": n, "max_abs_diff": round(float(np.abs(ours - sv).max()), 6),
           "top5_same_order": round(float((top(ours) == top(sv)).all(-1).mean()), 4), "shap": shap.__version__}
    json.dump(out, open("results/detector/shap_check.json", "w"), indent=1)
    print(out)


if __name__ == "__main__":
    main()
