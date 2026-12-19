# clearer tool output test, judged by the plan in results/agent/clear_plan.md. run: python -m eval.clear
import csv
import json
import os
from eval.score import load
from eval.policy import block, paired
from eval.extra import wilson
from scipy.stats import binomtest, fisher_exact

CASES = ["case04", "case06", "case09", "case13", "case16", "case18", "case22", "case24"]


def audit():
    # blind audit rows, un-blinded with the key written when the folders were mixed
    if not os.path.exists("results/agent/clear_audit.csv"):
        return None
    rows = list(csv.DictReader(open("results/agent/clear_audit.csv")))
    if any(not r["meaning_ok"].strip() for r in rows):
        return None  # sheet not filled in yet
    key = json.load(open("results/agent/clear_key.json"))
    tot, typ, per = {}, {}, {}
    for r in rows:
        cfg, case = key[r["run"]].split("/")
        w = r["meaning_ok"].strip().lower() == "no"
        for d, k in [(tot, cfg), (typ, f"{r['type']}_{cfg}"), (per, (case, cfg))]:
            n, m = d.get(k, (0, 0))
            d[k] = (n + 1, m + w)
    out = {k: {"claims": n, "meaning_wrong": w, "share": round(w / n, 3), "wilson": wilson(w, n)} for k, (n, w) in tot.items()}
    out["by_type"] = {k: f"{w}/{n}" for k, (n, w) in sorted(typ.items())}
    share = lambda c, k: per[(c, k)][1] / per[(c, k)][0]
    better = sum(share(c, "clear") < share(c, "lean") for c in CASES)
    worse = sum(share(c, "clear") > share(c, "lean") for c in CASES)
    out["cases_clear_better"], out["cases_clear_worse"] = better, worse
    out["sign_p"] = round(float(binomtest(worse, better + worse).pvalue), 3)
    a, b = tot["clear"], tot["lean"]
    out["fisher_p"] = round(float(fisher_exact([[a[1], a[0] - a[1]], [b[1], b[0] - b[1]]]).pvalue), 3)
    return out


def main():
    cl, le = load("runs/clear"), load("runs/lean")
    l1, l2 = le[le.rep == "r1"], le[le.rep == "r2"]
    out = {"clear": block(cl), "lean_r1": block(l1), "lean_r2": block(l2),
           "lean_r1_vs_clear": paired(l1, cl), "lean_r2_vs_clear": paired(l2, cl)}
    for k, d in [("clear", cl), ("lean_r1", l1), ("lean_r2", l2)]:
        out[k]["tokens"] = round(float((d.input_tokens + d.output_tokens).mean()))
        out[k]["resolve_rate"] = round(float(1 - d.unresolved.sum() / max(d.cited.sum(), 1)), 4)
    out["audit"] = audit()
    c = out["clear"]["counts"]
    low = min(out["lean_r1"]["counts"]["correct"], out["lean_r2"]["counts"]["correct"])
    out["criteria"] = {
        "meaning_errors_down": bool(out["audit"]) and out["audit"]["clear"]["share"] < out["audit"]["lean"]["share"],
        "accuracy_not_below_lean": c["correct"] >= low,
        "benign_called_attack_not_up": c["benign_called_attack"] <= out["lean_r1"]["counts"]["benign_called_attack"]}
    out["success"] = all(out["criteria"].values())
    out["per_case"] = l1[["case", "label", "detector", "agent"]].merge(
        cl[["case", "agent"]], on="case", suffixes=("_lean", "_clear")).to_dict("records")
    json.dump(out, open("results/agent/clear.json", "w"), indent=1)
    for k in ["lean_r1", "lean_r2", "clear"]:
        s = out[k]
        print(k, s["counts"], "valid", s["valid_rate"], "complete", s["complete_rate"], "resolve", s["resolve_rate"],
              "flag", s["flagged"], s["tokens"], "tok", s["joules"], "J", s["seconds"], "s")
    print(out["lean_r1_vs_clear"], out["lean_r2_vs_clear"])
    print("audit", out["audit"])
    print(out["criteria"], "success:", out["success"])
    for r in out["per_case"]:
        print(r)


if __name__ == "__main__":
    main()
