# what the llm sees from a tool result: full json (base) or short cards (lean)
import json


def render(tool, res, compact):
    if not compact:
        return json.dumps(res, default=str)
    return "\n".join(CARD[tool](e) for e in res["evidence"])


def obs(e):
    parts = []
    for o in e["observations"]:
        f, v = o["feature"], o["value"]
        if "meaning" in o:
            parts.append(f"{f}={v} ({o['meaning']}{'; ' + o['flag'] if 'flag' in o else ''})")
        elif "benign_percentile" in o:
            if o["flag"].startswith("within"):
                parts.append(f"{f}={v} (normal)")
            else:
                parts.append(f"{f}={v} ({o['flag']}, median {o['benign_median']}, pct {o['benign_percentile']})")
        elif "benign_share" in o:
            parts.append(f"{f}={v} ({o['flag']})" if "%" in o.get("flag", "") else f"{f}={v} (benign share {o['benign_share']})")
        else:
            parts.append(f"{f}={v}")
    s = f"{e['evidence_id']} {e['record_id']}: " + "; ".join(parts)
    return s + (f". Reading: {e['reading']}" if "reading" in e else "")


def det(e):
    top = sorted(e["class_scores"].items(), key=lambda kv: -kv[1])[:3]
    s = ", ".join(f"{c} {p}" for c, p in top)
    s = f"{e['evidence_id']} model {e['model_id']}: predicted {e['predicted_class']}; scores {s}; conformal set {e['conformal_set']}"
    return s + (f". Reading: {e['reading']}" if "reading" in e else "")


def shap(e):
    c = "; ".join(f"{x['feature']}={x['value']} {x['shap']:+}" for x in e["contributions"])
    s = f"{e['evidence_id']} shap for {e['target_class']} (raw log-odds, base {e['base_value']}, total {e['raw_score']}): {c}"
    return s + (f". Reading: {e['reading']}" if "reading" in e else "")


def kb(e):
    t = e["text"] if len(e["text"]) <= 320 else e["text"][:320].rsplit(" ", 1)[0] + " ..."
    note = f" [note: {e['note']}]" if "note" in e else ""
    return f"{e['evidence_id']} [{e['passage_id']}] {e['title']} ({e['source']}){note}: {t}"


def cf(e):
    return (f"{e['evidence_id']} reset {e['reset_to_benign_median']} to benign median: "
            f"{e['class_before']} {e['score_before']} -> {e['class_after']} {e['score_after']} (flipped {e['flipped']})")


CARD = {"inspect_traffic": obs, "run_detector": det, "explain_prediction": shap,
        "search_knowledge": kb, "what_if": cf}
