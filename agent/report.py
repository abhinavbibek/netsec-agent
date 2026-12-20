# readable incident report from assessment + evidence + check
import json


def write(run_dir):
    a = json.load(open(f"{run_dir}/assessment.json"))
    ev = json.load(open(f"{run_dir}/evidence.json"))
    c = json.load(open(f"{run_dir}/check.json"))
    u = a["usage"]
    L = [f"# Incident report: {a['case_id']}", "",
         f"- investigation: `{a['investigation_id']}` ({a['config']} config, {a['run_type']} run)",
         f"- record: `{a['record_id']}`",
         f"- **decision: {a['decision']}**" + (f", suspected class **{a['suspected_class']}**" if a["suspected_class"] != "none" else ""),
         f"- severity: {a['severity']} | assessment confidence: {a['assessment_confidence']} | human review: {'yes' if a['human_review'] else 'no'}",
         f"- status: {a['status']} (stop: {a['stop_reason']})", "", "## Key findings", ""]
    for f in a["key_findings"]:
        L.append(f"- *{f['type']}*: {f['claim']} [{', '.join(f['evidence'])}]")
    L += ["", "## Alternative explanations", ""]
    L += [f"- {x['explanation']}" + (f" [{', '.join(x['evidence'])}]" if x["evidence"] else "") for x in a["alternatives"]] or ["- none given"]
    L += ["", "## Limitations", ""] + [f"- {x}" for x in a["limitations"]] or ["- none given"]
    L += ["", "## Recommended response", "", a["recommended_response"], "", "## Evidence", "",
          "| id | tool | call | content |", "|---|---|---|---|"]
    for eid, e in ev.items():
        d = e["data"]
        if e["tool"] == "search_knowledge":
            s = f"{d['passage_id']}: {d['title']} ({d['source']}) <{d['url']}>"
        elif e["tool"] == "run_detector":
            s = f"{d['model_id']} predicted {d['predicted_class']}, set {d['conformal_set']}, scores {d['class_scores']}"
        elif e["tool"] == "explain_prediction":
            top = ", ".join(f"{x['feature']} {x['shap']:+}" for x in d["contributions"][:5])
            s = f"SHAP for {d['target_class']} (raw log-odds): {top}"
        elif e["tool"] == "inspect_traffic":
            fl = [f"{o['feature']}={o['value']}" for o in d["observations"] if "flag" in o and not o["flag"].startswith(("within", "common"))]
            s = f"{d['record_id']}: {len(d['observations'])} features; off-benign: {', '.join(fl) or 'none'}"
        else:
            s = json.dumps({k: v for k, v in d.items() if k != "evidence_id"})
        s = s.replace("|", "\\|")  # a pipe in a title would split the table row
        L.append(f"| {eid} | {e['tool']} | {e['call_id']} | {s} |")
    L += ["", "## Validation", "",
          f"- hash chain intact: {c['hash_chain_ok']}",
          f"- required tools completed: {c['required_tools_ok']}" + (f" (missing {c['missing_tools']})" if c["missing_tools"] else ""),
          f"- cited evidence ids resolving: {c['cited_ids'] - c['unresolved_ids']}/{c['cited_ids']}",
          f"- claims flagged by the automatic check: {c['unsupported_claims']}/{c['claims']}",
          f"- failed tool calls kept in trace: {c['failed_calls']}",
          f"- follow-up on ambiguous conformal set: {'not needed' if c.get('followup_ok') is None else c['followup_ok']}",
          f"- overall valid: {c['valid']}", "",
          "## Resources", "",
          f"{u['seconds']} s, {u['llm_calls']} llm calls, {u['tool_calls']} tool calls, "
          f"{u['input_tokens']} input / {u['output_tokens']} output tokens, "
          f"{u['joules']} J package energy ({u['net_joules']} J above idle), peak rss {u['peak_rss_mb']} MB"]
    open(f"{run_dir}/report.md", "w").write("\n".join(L) + "\n")
