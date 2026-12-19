# pick fixed held-out cases and write the label-free pool. run: python -m eval.cases
# a second set with the same plan and no shared records: python -m eval.cases --seed 8 --name fresh
import argparse, json, os
import pandas as pd
from ids import feats as F

SEED = 7
S = pd.read_parquet("results/detector/test_scores.parquet")
S["ok"] = S.pred == S.y

# (group, filter, how many) - groups say why a case is in the set
PLAN = [
    ("standard", "y=='benign' and ok and set_size==1", 3),
    ("standard", "subtype=='syn' and ok and set_size==1", 1),
    ("standard", "subtype=='udp' and ok and set_size==1", 1),
    ("standard", "subtype=='slowloris' and ok and set_size==1", 1),
    ("standard", "subtype=='icmp' and ok and set_size==1", 1),
    ("standard", "subtype=='portscan_tcp' and ok and set_size==1", 1),
    ("standard", "subtype=='os_fingerprinting' and ok and set_size==1", 1),
    ("standard", "subtype=='ssh' and ok and set_size==1", 1),
    ("standard", "subtype=='ftp' and ok and set_size==1", 1),
    ("standard", "subtype=='sql_injection' and ok and set_size==1", 1),
    ("standard", "subtype=='xss' and ok and set_size==1", 1),
    ("standard", "subtype=='dir_bruteforce' and ok and set_size==1", 1),
    ("standard", "subtype=='http_flood' and ok and set_size==1", 1),
    ("misclassified", "y=='benign' and pred=='dos'", 2),
    ("misclassified", "y=='benign' and pred=='bruteforce'", 1),
    ("misclassified", "y=='dos' and pred=='benign'", 1),
    ("misclassified", "y=='bruteforce' and pred=='dos'", 1),
    ("misclassified", "y=='probe' and pred=='benign'", 1),
    ("ambiguous", "ok and set_size>1 and y=='benign'", 1),
    ("ambiguous", "ok and set_size>1 and y=='bruteforce'", 1),
    ("ambiguous", "ok and set_size>1 and y=='dos'", 1),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=SEED)
    ap.add_argument("--name", default="")
    a = ap.parse_args()
    os.makedirs("cases", exist_ok=True)
    te = pd.read_parquet("data/proc/test.parquet")
    rows, used = [], set()
    if a.name:
        used = {c["record_id"] for c in json.load(open("cases/cases.json"))}
    else:
        te[["rid"] + F.FEATURES + ["history"]].to_parquet("data/proc/pool.parquet", index=False)

    for grp, q, k in PLAN:
        pick = S.query(q)
        pick = pick[~pick.rid.isin(used)].sample(k, random_state=a.seed)
        used |= set(pick.rid)
        for r in pick.itertuples():
            rows.append((grp, q, r))
    cases, labels = [], {}
    for i, (grp, q, r) in enumerate(rows, 1):
        cid = f"{a.name or 'case'}{i:02d}"
        cases.append({"case_id": cid, "record_id": r.rid})
        labels[cid] = {"record_id": r.rid, "label": r.y, "label6": r.y6, "subtype": r.subtype,
                       "group": grp, "rule": q, "detector_pred": r.pred, "set_size": int(r.set_size)}
    if a.name:
        from eval.plaus import plausible
        pool = te.set_index("rid")
        for v in labels.values():
            r = pool.loc[v["record_id"]]
            v["plausible"] = plausible(v["subtype"], r.proto, r.service, int(r.dst_port))
    pre = f"cases/{a.name}_" if a.name else "cases/"
    json.dump(cases, open(pre + "cases.json", "w"), indent=1)
    json.dump(labels, open(pre + "labels.json", "w"), indent=1)
    print(pd.DataFrame(labels).T[["label", "subtype", "group", "detector_pred", "set_size"]].to_string())


if __name__ == "__main__":
    main()
