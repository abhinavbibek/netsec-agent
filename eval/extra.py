# extra numbers for the report: rule baseline, intervals, sign tests, workload. run: python -m eval.extra
import csv, glob, json
import numpy as np
import pandas as pd
from scipy.stats import binomtest, beta
from agent.check import numbers
from eval.score import LABELS

RUNS = ["runs/base", "runs/lean"]


def wilson(k, n, z=1.96):
    if n == 0:
        return None
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(k / n, 3), round(c - h, 3), round(c + h, 3)]


def cp_upper(k, n, a=0.05):
    # two-sided clopper-pearson upper bound
    return round(float(beta.ppf(1 - a / 2, k + 1, n - k)), 3)


def boot(per_case, reps=10000, seed=0):
    # bootstrap over cases, so the two repeats of a case stay together
    r = np.random.default_rng(seed)
    v = per_case.values
    m = [v[r.integers(0, len(v), len(v))].mean() for _ in range(reps)]
    return [round(float(v.mean()), 3), round(float(np.percentile(m, 2.5)), 3), round(float(np.percentile(m, 97.5)), 3)]


def sign(a, b):
    # exact sign test on cases where the two disagree
    w, l = int((a > b).sum()), int((a < b).sum())
    return {"first_better": w, "second_better": l, "p": round(binomtest(w, w + l).pvalue, 3) if w + l else None}


def main():
    d = pd.read_csv("results/agent/per_case.csv")
    d = d[d.run.isin(RUNS + ["runs/lean-diagnostic"])].copy()
    d["single"] = d.case.map(lambda c: LABELS[c]["set_size"] == 1)
    d["rule"] = np.where(d.single, d.detector, "abstain")      # detector, abstain when the set is not one class
    d["ok"] = d.agent == d.label
    out = {}
    std = d[d.run.isin(RUNS)]
    for run, x in std.groupby("run"):
        ben = x[x.label == "benign"]
        att = x[x.label != "benign"]
        pc = x.groupby("case").ok.mean()
        out[run] = {
            "strict_accuracy_case_boot": boot(pc),
            "benign_called_attack": f"{int((~ben.agent.isin(['benign', 'abstain'])).sum())}/{len(ben)}",
            "benign_cases_fpr_upper95": cp_upper(int((~ben.agent.isin(['benign', 'abstain'])).groupby(ben.case).max().sum()), ben.case.nunique()),
            "benign_called_benign": f"{int((ben.agent == 'benign').sum())}/{len(ben)}",
            "attack_called_benign": f"{int((att.agent == 'benign').sum())}/{len(att)}",
            "attack_called_benign_no_review": f"{int(((att.agent == 'benign') & ~att.human_review).sum())}/{len(att)}",
            # runs that still land on an analyst: an attack verdict or human review
            "needs_analyst": f"{int(((~x.agent.isin(['benign', 'abstain'])) | x.human_review).sum())}/{len(x)}",
            "without_case01_case16": round(float(x[~x.case.isin(['case01', 'case16'])].ok.mean()), 3),
        }
    x = std[std.run == "runs/base"]
    det_alerts = int((x.detector != "benign").sum())
    out["detector"] = {"strict_accuracy": round(float((x.detector == x.label).mean()), 3), "alerts": f"{det_alerts}/{len(x)}",
                       "benign_called_attack": f"{int(((x.label == 'benign') & (x.detector != 'benign')).sum())}/{int((x.label == 'benign').sum())}"}
    ben = x[x.label == "benign"]
    dec = x.rule != "abstain"
    out["rule_on_cases"] = {"strict_accuracy": round(float((x.rule == x.label).mean()), 3),
                            "coverage": round(float(dec.mean()), 3),
                            "accuracy_decided": round(float((x.rule == x.label)[dec].mean()), 3),
                            "benign_called_attack": f"{int((~ben.rule.isin(['benign', 'abstain'])).sum())}/{len(ben)}",
                            "plausible_accuracy_decided": round(float((x.rule == x.label)[dec & x.plausible].mean()), 3)}
    s = pd.read_parquet("results/detector/test_scores.parquet")
    one, b = s.set_size == 1, s.y == "benign"
    out["rule_on_test"] = {"coverage": round(float(one.mean()), 4), "accuracy_decided": round(float((s.pred == s.y)[one].mean()), 4),
                           "benign_fpr": round(float(((s.pred != "benign") & one & b).sum() / b.sum()), 4),
                           "detector_benign_fpr": round(float(((s.pred != "benign") & b).sum() / b.sum()), 4)}
    pb = std[std.run == "runs/base"].groupby("case").ok.mean()
    pl = std[std.run == "runs/lean"].groupby("case").ok.mean()
    out["base_vs_lean_sign"] = sign(pb, pl)
    lr = d[(d.run == "runs/lean")]
    r1, r2 = lr[lr.rep == "r1"].set_index("case"), lr[lr.rep == "r2"].set_index("case")
    dg = d[d.run == "runs/lean-diagnostic"].set_index("case")
    out["h2"] = {"lean_r1_vs_r2_changed": int((r1.agent != r2.agent).sum()),
                 "lean_r1_vs_no_kb_changed": int((r1.agent != dg.agent.reindex(r1.index)).sum()),
                 "sign_r1_vs_no_kb": sign(r1.ok.astype(int), dg.ok.reindex(r1.index).astype(int)),
                 "sign_r2_vs_no_kb": sign(r2.ok.astype(int), dg.ok.reindex(r2.index).astype(int))}
    # claim-by-claim audit, counted once the sheet is filled in
    rows = list(csv.DictReader(open("results/agent/audit.csv")))
    filled = all(r["meaning_ok"].strip() for r in rows)
    out["audit_meaning_errors"] = wilson(sum(r["meaning_ok"].strip() == "no" for r in rows), len(rows)) if filled else None
    # claims with no number pass the numeric check by default
    tot = nonum = 0
    for f in glob.glob("runs/base/r*/*/check.json") + glob.glob("runs/lean/r*/*/check.json"):
        for c in json.load(open(f))["detail"]:
            tot += 1
            nonum += not numbers(c["claim"])
    out["claims_without_numbers"] = f"{nonum}/{tot}"
    d2 = pd.read_csv("results/agent/per_case.csv")
    w = d2[d2.run.isin(RUNS)].assign(w=lambda t: t.joules / t.seconds).groupby("run").w.agg(["mean", "std"]).round(2)
    out["package_watts"] = w.to_dict(orient="index")
    out["detector_test"] = detector()
    json.dump(out, open("results/agent/extra.json", "w"), indent=1)
    print(json.dumps(out, indent=1))


def detector():
    # per-class coverage, flow-weighted accuracy, per-subtype recall
    s = pd.read_parquet("results/detector/test_scores.parquet")
    q = json.load(open("results/detector/metrics.json"))["conformal"]["qhat"]
    cls = list(q)
    p = s[[f"p_{c}" for c in cls]].values
    inset = p >= 1 - np.array([q[c] for c in cls])
    hit = inset[np.arange(len(s)), [cls.index(y) for y in s.y]]
    ok = s.pred == s.y
    out = {"coverage_per_class": {c: round(float(hit[s.y == c].mean()), 4) for c in cls},
           "coverage_flow_weighted": round(float(np.average(hit, weights=s.n)), 4),
           "accuracy_flow_weighted": round(float(np.average(ok, weights=s.n)), 4)}
    sub = {}
    for k, g in s[s.y != "benign"].groupby("subtype"):
        sub[k] = {"rows": len(g), "family": g.y.iloc[0], "recall": round(float((g.pred == g.y).mean()), 3),
                  "pred": g.pred.value_counts(normalize=True).round(3).to_dict()}
    out["subtype"] = sub
    return out


if __name__ == "__main__":
    main()
