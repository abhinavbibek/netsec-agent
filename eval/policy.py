# decision rule experiment, judged by the plan in results/agent/policy_plan.md. run: python -m eval.policy
import json
import numpy as np
from scipy.stats import binomtest
from eval.score import load, quality, LABELS as LAB


def counts(df):
    ben = df.label == "benign"
    att = ~ben
    return {"abstain": int((df.agent == "abstain").sum()),
            "correct": int((df.agent == df.label).sum()),
            "benign_called_attack": int((ben & ~df.agent.isin(["benign", "abstain"])).sum()),
            "benign_called_benign": int((ben & (df.agent == "benign")).sum()),
            "attack_called_benign": int((att & (df.agent == "benign")).sum()),
            "n_benign": int(ben.sum()), "n": len(df)}


def block(df):
    p = df[df.plausible]
    return {"quality": quality(df, "agent"), "detector": quality(df, "detector"), "counts": counts(df),
            "plausible": {"quality": quality(p, "agent"), "counts": counts(p)},
            "valid_rate": round(float(df.valid.mean()), 4),
            "complete_rate": round(float((df.status == "complete").mean()), 4),
            "flagged": f"{int(df.unsupported.sum())}/{int(df.claims.sum())}",
            "human_review": int(df.human_review.sum()),
            "joules": round(float(df.joules.mean()), 1), "seconds": round(float(df.seconds.mean()), 1),
            "tool_calls": round(float(df.tool_calls.mean()), 2)}


def paired(a, b):
    # same cases, a vs b: who is right where the other is wrong
    m = a.merge(b, on="case", suffixes=("_a", "_b"))
    ra, rb = m.agent_a == m.label_a, m.agent_b == m.label_b
    wa, wb = int((ra & ~rb).sum()), int((~ra & rb).sum())
    changed = int((m.agent_a != m.agent_b).sum())
    p = binomtest(wb, wa + wb).pvalue if wa + wb else 1.0
    return {"a_only_right": wa, "b_only_right": wb, "sign_p": round(float(p), 3), "changed": changed}


def two_keys(df):
    # worked out after the runs: detector keeps a sure attack call, benign needs a sure detector and the agent
    ss = df.case.map(lambda c: LAB[c]["set_size"])
    def pick(d, a, s):
        if s == 1 and d != "benign":
            return d
        if a not in ("benign", "abstain"):
            return a
        return "benign" if s == 1 and d == "benign" and a == "benign" else "review"
    p = np.array([pick(d, a, s) for d, a, s in zip(df.detector, df.agent, ss)])
    rule = np.where(ss == 1, df.detector, "abstain")
    ben, y = df.label.values == "benign", df.label.values
    return {"correct": int((p == y).sum()), "n": len(df),
            "false_alarm": int((ben & ~np.isin(p, ["benign", "review"])).sum()),
            "missed": int((~ben & (p == "benign")).sum()), "to_person": int((p == "review").sum()),
            "same_as_rule": bool((np.where(p == "review", "abstain", p) == rule).all())}


def main():
    fl, fp = load("runs/fresh/lean"), load("runs/fresh/policy")
    pol = load("runs/policy")
    l1 = load("runs/lean")
    out = {"fresh_lean": block(fl), "fresh_policy": block(fp), "first_policy": block(pol),
           "first_lean_r1": block(l1[l1.rep == "r1"]), "first_lean_r2": block(l1[l1.rep == "r2"]),
           "fresh_lean_vs_policy": paired(fl, fp),
           "first_lean_r1_vs_policy": paired(l1[l1.rep == "r1"], pol)}
    a, b = out["fresh_lean"]["counts"], out["fresh_policy"]["counts"]
    out["criteria"] = {"abstains_less": b["abstain"] < a["abstain"],
                       "strict_accuracy_up": b["correct"] > a["correct"],
                       "benign_called_attack_not_up": b["benign_called_attack"] <= a["benign_called_attack"]}
    out["success"] = all(out["criteria"].values())
    out["two_keys"] = {"first_lean": two_keys(l1), "fresh_lean": two_keys(fl)}
    out["per_case"] = fl[["case", "label", "detector", "agent"]].merge(
        fp[["case", "agent"]], on="case", suffixes=("_lean", "_policy")).to_dict("records")
    json.dump(out, open("results/agent/policy.json", "w"), indent=1)
    for k in ["fresh_lean", "fresh_policy", "first_lean_r1", "first_lean_r2", "first_policy"]:
        s = out[k]
        print(k, s["counts"], "acc", s["quality"]["accuracy_all"], "dec", s["quality"]["accuracy_decided"],
              "det", s["detector"]["accuracy_all"], "plaus", s["plausible"]["quality"]["accuracy_all"],
              s["plausible"]["counts"], "valid", s["valid_rate"], "flag", s["flagged"], s["joules"], "J", s["seconds"], "s")
    print(out["fresh_lean_vs_policy"], out["first_lean_r1_vs_policy"])
    print(out["criteria"], "success:", out["success"])
    print("two keys", out["two_keys"])
    for r in out["per_case"]:
        print(r)


if __name__ == "__main__":
    main()
