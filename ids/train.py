# train lightgbm, evaluate on test, calibrate conformal sets. run: python -m ids.train
import hashlib, json, os, time, warnings
import numpy as np
import pandas as pd
import lightgbm as lgb
from sklearn.metrics import (accuracy_score, precision_recall_fscore_support,
                             confusion_matrix, f1_score)
from ids import feats as F

warnings.filterwarnings("ignore", category=DeprecationWarning)
PROC, MODELS, RES = "data/proc", "models", "results/detector"
CLASSES = ["benign", "bruteforce", "dos", "probe", "web"]
ALPHA = 0.02
PARAMS = dict(objective="multiclass", learning_rate=0.1, num_leaves=63, min_child_samples=40,
              subsample=0.8, subsample_freq=1, colsample_bytree=0.8, class_weight=None,
              n_estimators=1500, random_state=42, n_jobs=8, verbose=-1)


def frame(df, cats):
    X = df[F.FEATURES].copy()
    for c in F.CAT:
        X[c] = pd.Categorical(X[c], categories=cats[c])
    return X


def metrics(y, p, classes):
    pr, rc, f1, _ = precision_recall_fscore_support(y, p, labels=classes, zero_division=0)
    ben = np.asarray(y) == "benign"
    return {"accuracy": accuracy_score(y, p),
            "precision_macro": float(pr.mean()), "recall_macro": float(rc.mean()),
            "f1_macro": f1_score(y, p, labels=classes, average="macro"),
            "fpr": float((np.asarray(p)[ben] != "benign").mean()),
            "per_class": {c: {"precision": float(a), "recall": float(b), "f1": float(d)}
                          for c, a, b, d in zip(classes, pr, rc, f1)},
            "confusion": confusion_matrix(y, p, labels=classes).tolist(), "labels": classes}


def conformal(proba, y, classes, alpha=ALPHA):
    # mondrian split conformal: one threshold per class, score = 1 - p(true class)
    q = {}
    for i, c in enumerate(classes):
        s = 1 - proba[y == c, i]
        n = len(s)
        q[c] = float(np.quantile(s, min(1, np.ceil((n + 1) * (1 - alpha)) / n), method="higher"))
    return q


def cset(proba, q, classes):
    return proba >= 1 - np.array([q[c] for c in classes])


def main():
    os.makedirs(MODELS, exist_ok=True); os.makedirs(RES, exist_ok=True)
    tr, va, te = (pd.read_parquet(f"{PROC}/{s}.parquet") for s in ["train", "val", "test"])
    cats = {c: sorted(tr[c].astype(str).unique()) for c in F.CAT}
    Xtr, Xva, Xte = frame(tr, cats), frame(va, cats), frame(te, cats)

    t0 = time.time()
    m = lgb.LGBMClassifier(**PARAMS)
    m.fit(Xtr, tr.y, eval_set=[(Xva, va.y)], callbacks=[lgb.early_stopping(50, verbose=False)])
    fit_s = time.time() - t0
    assert list(m.classes_) == CLASSES

    path = f"{MODELS}/lgbm.txt"
    m.booster_.save_model(path, num_iteration=m.best_iteration_)
    mid = "lgbm-5c-" + hashlib.sha256(open(path, "rb").read()).hexdigest()[:8]

    pva = m.predict_proba(Xva)
    qhat = conformal(pva, va.y.values, np.array(CLASSES))

    t0 = time.time()
    pte = m.predict_proba(Xte)
    pred_s = time.time() - t0
    yhat = np.array(CLASSES)[pte.argmax(1)]
    sets = cset(pte, qhat, CLASSES)
    res = metrics(te.y, yhat, CLASSES)
    res.update({"model_id": mid, "best_iter": int(m.best_iteration_), "fit_seconds": round(fit_s, 1),
                "predict_us_per_row": round(pred_s / len(te) * 1e6, 2), "model_kb": os.path.getsize(path) // 1024,
                "n_train": len(tr), "n_val": len(va), "n_test": len(te),
                "conformal": {"alpha": ALPHA, "qhat": qhat,
                              "coverage": float(sets[np.arange(len(te)), np.searchsorted(CLASSES, te.y)].mean()),
                              "avg_set_size": float(sets.sum(1).mean()),
                              "singleton_rate": float((sets.sum(1) == 1).mean()),
                              "empty_rate": float((sets.sum(1) == 0).mean())}})
    json.dump(res, open(f"{RES}/metrics.json", "w"), indent=1)
    json.dump({"model_id": mid, "classes": CLASSES, "cats": cats, "qhat": qhat, "alpha": ALPHA,
               "features": F.FEATURES}, open(f"{MODELS}/meta.json", "w"), indent=1)

    # keep test scores for the agent tools and for picking cases
    out = te[["rid", "y", "y6", "subtype", "n"]].copy()
    out["pred"] = yhat
    for i, c in enumerate(CLASSES):
        out[f"p_{c}"] = pte[:, i]
    out["set_size"] = sets.sum(1)
    out.to_parquet(f"{RES}/test_scores.parquet", index=False)

    print(mid, "iters", m.best_iteration_, f"fit {fit_s:.0f}s")
    print({k: round(v, 4) for k, v in res.items() if isinstance(v, float)})
    print({c: round(v["f1"], 4) for c, v in res["per_class"].items()})
    print(res["conformal"])
    print(pd.DataFrame(res["confusion"], index=CLASSES, columns=CLASSES))


if __name__ == "__main__":
    main()
