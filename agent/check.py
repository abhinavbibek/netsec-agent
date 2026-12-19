# validate one investigation: hash chain, required tools, evidence ids, numbers in claims
import hashlib, json, re, sys

REQUIRED = ["inspect_traffic", "run_detector", "explain_prediction", "search_knowledge"]
WANT = {"observed": ("OBS", "CF"), "model": ("DET", "SHAP", "CF"), "knowledge": ("KB",)}
# drop ids and named tokens (OBS1, T1046, p95, rfc4987, 5G) before reading numbers
NOISE = re.compile(r"\b(?:[A-Za-z_]+\d+[A-Za-z0-9_.]*|(?<![.\d])\d+(?:[a-df-zA-DF-Z]|[eE](?![-+]?\d))\w*)\b")
LEAD = re.compile(r"^((?:OBS|DET|SHAP|KB|CF)\d+)\s*[:(-]")
NUM = re.compile(r"(?<![\w.])[-+]?\d+(?:\.\d+)?(?:e[-+]?\d+)?%?")


def numbers(obj, out=None):
    out = set() if out is None else out
    if isinstance(obj, bool):
        return out
    if isinstance(obj, (int, float)):
        out.add(float(obj))
    elif isinstance(obj, str):
        for t in NUM.findall(NOISE.sub(" ", obj)):
            out.add(float(t.rstrip("%")))
    elif isinstance(obj, dict):
        for v in obj.values():
            numbers(v, out)
    elif isinstance(obj, list):
        for v in obj:
            numbers(v, out)
    return out


def close(a, pool):
    for b in pool:
        if abs(a - b) <= max(1e-9, 0.011 * abs(b)):
            return True
        # rounding as written, e.g. 0.93 for 0.9312 or 93% for 0.9312
        d = len(str(a).split(".")[1]) if "." in str(a) else 0
        if round(b, d) == a or round(b * 100, max(d - 2, 0)) == a or round(b * 100, d) == a:
            return True
    return False


def chain(recs):
    prev = "0" * 64
    for r in recs:
        body = {k: v for k, v in r.items() if k != "hash"}
        if r["prev_hash"] != prev:
            return False
        if hashlib.sha256(json.dumps(body, sort_keys=True, default=str).encode()).hexdigest() != r["hash"]:
            return False
        prev = r["hash"]
    return True


def check(run_dir):
    recs = [json.loads(l) for l in open(f"{run_dir}/trace.jsonl")]
    a = json.load(open(f"{run_dir}/assessment.json"))
    tools = [r for r in recs if r["type"] == "tool"]
    ok_tools = {r["tool"] for r in tools if r["status"] == "ok"}
    ev = {}
    for r in tools:
        for item in (r["result"] or {}).get("evidence", []):
            ev[item["evidence_id"]] = item

    claims = [dict(c, kind=c.get("type")) for c in a.get("key_findings", [])]
    claims += [{"claim": x.get("explanation", ""), "evidence": x.get("evidence", []), "kind": "alternative"}
               for x in a.get("alternatives", [])]
    rows, cited, unresolved, pasted = [], 0, 0, 0
    for c in claims:
        ids = []
        # the model sometimes pastes the whole card line, keep its leading id
        for i in c.get("evidence") or []:
            m = LEAD.match(i) if i not in ev else None
            pasted += bool(m)
            ids.append(m.group(1) if m else i)
        cited += len(ids)
        bad = [i for i in ids if i not in ev]
        unresolved += len(bad)
        pool = set()
        for i in ids:
            if i in ev:
                numbers(ev[i], pool)
        nums = sorted(numbers(c.get("claim", "")))
        miss = [n for n in nums if not close(n, pool)]
        want = WANT.get(c["kind"])
        wrong_type = bool(want) and not any(i.startswith(want) for i in ids if i in ev)
        why = []
        if not ids and c["kind"] != "alternative":
            why.append("no evidence cited")
        if bad:
            why.append(f"unresolved ids {bad}")
        if miss:
            why.append(f"numbers not in cited evidence {miss}")
        if wrong_type:
            why.append(f"{c['kind']} claim without {'/'.join(want)} evidence")
        rows.append({"kind": c["kind"], "claim": c.get("claim", ""), "evidence": ids,
                     "supported": not why, "issues": why})

    # an ambiguous conformal set needs what_if or an explanation of another class
    det = [r["result"]["evidence"][0] for r in tools if r["tool"] == "run_detector" and r["status"] == "ok"]
    followup = None
    if det and det[-1]["ambiguous"]:
        followup = any(r["status"] == "ok" and (r["tool"] == "what_if" or (
            r["tool"] == "explain_prediction" and r["result"]["evidence"][0]["target_class"] != det[-1]["predicted_class"]))
            for r in tools)

    res = {"investigation_id": recs[0]["investigation_id"], "case_id": a["case_id"],
           "hash_chain_ok": chain(recs),
           "required_tools_ok": all(t in ok_tools for t in REQUIRED),
           "missing_tools": [t for t in REQUIRED if t not in ok_tools],
           "failed_calls": sum(r["status"] != "ok" for r in tools),
           "cited_ids": cited, "unresolved_ids": unresolved,
           "ids_resolve": unresolved == 0, "pasted_ids": pasted,
           "claims": len(rows), "unsupported_claims": sum(not r["supported"] for r in rows),
           "kb_cited": any(i.startswith("KB") for r in rows for i in r["evidence"]),
           "followup_ok": followup, "detail": rows}
    res["valid"] = res["hash_chain_ok"] and res["required_tools_ok"] and res["ids_resolve"] and followup is not False
    json.dump(res, open(f"{run_dir}/check.json", "w"), indent=1)
    return res


if __name__ == "__main__":
    r = check(sys.argv[1])
    print(json.dumps({k: v for k, v in r.items() if k != "detail"}, indent=1))
    for d in r["detail"]:
        if not d["supported"]:
            print("unsupported:", d["claim"][:100], d["issues"])
