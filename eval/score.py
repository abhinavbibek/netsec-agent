# score agent runs against hidden labels. run: python -m eval.score runs/base runs/lean
import glob, json, os, sys
import numpy as np
import pandas as pd
from sklearn.metrics import f1_score

CLASSES = ["benign", "bruteforce", "dos", "probe", "web"]
LABELS = json.load(open("cases/labels.json"))
if os.path.exists("cases/fresh_labels.json"):
    LABELS |= json.load(open("cases/fresh_labels.json"))


def agent_class(a):
    if a["decision"] == "benign":
        return "benign"
    if a["decision"] == "attack":
        return a["suspected_class"] if a["suspected_class"] in CLASSES else "attack_unknown"
    return "abstain"


def load(run_root):
    rows = []
    for f in sorted(glob.glob(f"{run_root}/r*/*/assessment.json")):
        d = os.path.dirname(f)
        a, c = json.load(open(f)), json.load(open(f"{d}/check.json"))
        lab = LABELS[a["case_id"]]
        rows.append({"run": run_root, "rep": d.split("/")[-2], "case": a["case_id"], "label": lab["label"],
                     "group": lab["group"], "plausible": lab.get("plausible", True), "detector": lab["detector_pred"], "agent": agent_class(a),
                     "decision": a["decision"], "status": a["status"], "human_review": a["human_review"],
                     "valid": c["valid"], "tools_ok": c["required_tools_ok"], "cited": c["cited_ids"],
                     "unresolved": c["unresolved_ids"], "claims": c["claims"], "unsupported": c["unsupported_claims"],
                     "failed_calls": c["failed_calls"], "kb_cited": c["kb_cited"], **a["usage"]})
    return pd.DataFrame(rows)


def quality(df, col):
    y, p = df.label.values, df[col].values
    ben = y == "benign"
    attack_pred = ~np.isin(p, ["benign", "abstain"])
    decided = p != "abstain"
    return {"n": len(df),
            "accuracy_all": round(float((y == p).mean()), 4),                     # abstain counts as wrong
            "accuracy_decided": round(float((y[decided] == p[decided]).mean()), 4) if decided.any() else None,
            "coverage": round(float(decided.mean()), 4),
            "macro_f1": round(f1_score(y, p, labels=CLASSES, average="macro", zero_division=0), 4),
            "binary_accuracy": round(float(((y != "benign") == attack_pred)[decided].mean()), 4) if decided.any() else None,
            "fpr": round(float(attack_pred[ben].mean()), 4) if ben.any() else None,
            "abstain_rate": round(float((p == "abstain").mean()), 4)}


def summary(df):
    s = {"agent": quality(df, "agent"), "detector_same_cases": quality(df, "detector")}
    s["incomplete_rate"] = round(float((df.status != "complete").mean()), 4)
    s["required_tools_complete"] = round(float(df.tools_ok.mean()), 4)
    s["evidence_resolve_rate"] = round(float(1 - df.unresolved.sum() / max(df.cited.sum(), 1)), 4)
    s["unsupported_claim_rate"] = round(float(df.unsupported.sum() / max(df.claims.sum(), 1)), 4)
    s["valid_rate"] = round(float(df.valid.mean()), 4)
    s["human_review_rate"] = round(float(df.human_review.mean()), 4)
    dw, aw = df.detector != df.label, df.agent != df.label
    s["agent_fixes_detector"] = int((dw & ~aw).sum())
    s["agent_breaks_detector"] = int((~dw & aw).sum())
    res = {}
    for k in ["seconds", "llm_seconds", "tool_seconds", "input_tokens", "output_tokens", "llm_calls",
              "tool_calls", "joules", "net_joules", "peak_rss_mb"]:
        v = df[k].astype(float)
        # per-rep means first, then spread across reps
        per = df.groupby("rep")[k].mean()
        res[k] = {"mean": round(float(v.mean()), 2), "std_cases": round(float(v.std()), 2),
                  "std_reps": round(float(per.std()), 2) if len(per) > 1 else None}
    res["peak_rss_mb"]["max"] = float(df.peak_rss_mb.max())
    s["resources_per_investigation"] = res
    s["by_group"] = {g: quality(d, "agent") for g, d in df.groupby("group")}
    # only cases whose label passes the protocol check in eval/plaus.py
    p = df[df.plausible]
    s["plausible_only"] = {"agent": quality(p, "agent"), "detector": quality(p, "detector")}
    return s


def main():
    out = {}
    os.makedirs("results/agent", exist_ok=True)
    frames = []
    for root in sys.argv[1:]:
        df = load(root)
        if df.empty:
            continue
        frames.append(df)
        out[os.path.basename(root)] = summary(df)
    pd.concat(frames).to_csv("results/agent/per_case.csv", index=False)
    json.dump(out, open("results/agent/summary.json", "w"), indent=1)
    for k, s in out.items():
        r = s["resources_per_investigation"]
        print(f"\n== {k}: agent {s['agent']}\n   detector {s['detector_same_cases']}")
        print(f"   tools {s['required_tools_complete']} resolve {s['evidence_resolve_rate']} unsupported {s['unsupported_claim_rate']} "
              f"fixes {s['agent_fixes_detector']} breaks {s['agent_breaks_detector']}")
        print(f"   plausible {s['plausible_only']}")
        print(f"   {r['seconds']['mean']}s  in {r['input_tokens']['mean']} out {r['output_tokens']['mean']} tok  "
              f"{r['joules']['mean']} J (net {r['net_joules']['mean']})  rss {r['peak_rss_mb']['max']} MB")


if __name__ == "__main__":
    main()
