import hashlib, json, os, time
from datetime import datetime, timezone
import ollama
from agent.tools import Tools, ToolError, SCHEMAS, PREFIX
from agent.meter import Meter
from agent import cards

REQUIRED = ["inspect_traffic", "run_detector", "explain_prediction", "search_knowledge"]

FINAL = {
    "type": "object",
    "properties": {
        "decision": {"type": "string", "enum": ["benign", "attack", "insufficient_evidence"]},
        "suspected_class": {"type": "string", "enum": ["none", "dos", "probe", "bruteforce", "web"]},
        "severity": {"type": "string", "enum": ["none", "low", "medium", "high"]},
        "assessment_confidence": {"type": "string", "enum": ["low", "medium", "high"]},
        "key_findings": {"type": "array", "items": {"type": "object", "properties": {
            "type": {"type": "string", "enum": ["observed", "model", "knowledge"]},
            "claim": {"type": "string"},
            "evidence": {"type": "array", "items": {"type": "string"}}},
            "required": ["type", "claim", "evidence"]}},
        "alternatives": {"type": "array", "items": {"type": "object", "properties": {
            "explanation": {"type": "string"},
            "evidence": {"type": "array", "items": {"type": "string"}}},
            "required": ["explanation", "evidence"]}},
        "limitations": {"type": "array", "items": {"type": "string"}},
        "recommended_response": {"type": "string"},
        "human_review": {"type": "boolean"},
    },
    "required": ["decision", "suspected_class", "severity", "assessment_confidence", "key_findings",
                 "alternatives", "limitations", "recommended_response", "human_review"],
}

ASK_FINAL = ("Now write the final assessment as JSON. Use only these evidence ids: {ids}. "
             "Each key finding needs at least one evidence id; copy numbers exactly from the evidence. "
             "When a claim mentions an observed or model value, cite that OBS/DET/SHAP id as well as any KB id. "
             "Include observed behaviour versus the benign reference, model evidence (explained class, supporting and opposing features), "
             "and a security interpretation citing knowledge passages (KB ids). "
             "If the decision is attack, suspected_class must be dos, probe, bruteforce or web; otherwise it is none. "
             "Give at least one alternative explanation and at least one limitation. "
             "Severity: none for benign, low for weak or conflicting signs, medium for a likely attack seen in one flow, "
             "high only when several independent kinds of evidence agree on a damaging attack. "
             "The decision must agree with your limitations: if the evidence cannot confirm an attack, decide insufficient_evidence (or benign if the benign explanation is better supported). "
             "Set human_review true when evidence conflicts or is missing.")

# same as ASK_FINAL, but the decision follows the conformal set unless an observation contradicts it
ASK_POLICY = ASK_FINAL.replace(
    "The decision must agree with your limitations: if the evidence cannot confirm an attack, decide insufficient_evidence "
    "(or benign if the benign explanation is better supported). ",
    "Follow the decision rule in your instructions: with a single-class conformal set, decide that class unless you cite "
    "an observation that contradicts it, and keep remaining doubts in limitations. Use insufficient_evidence only when the "
    "set has several classes and the evidence did not settle it, or when essential evidence is missing. ")
assert ASK_POLICY != ASK_FINAL


def problems(a):
    p = []
    if a["decision"] == "attack" and a["suspected_class"] == "none":
        p.append("decision is attack but suspected_class is none")
    if a["decision"] != "attack" and a["suspected_class"] != "none":
        p.append("suspected_class must be none unless the decision is attack")
    if not a.get("key_findings"):
        p.append("no key findings")
    if not a.get("alternatives"):
        p.append("no alternative explanation")
    if not a.get("limitations"):
        p.append("no limitation")
    return p


def differs(a, k):
    # does the assessment disagree with a single detector class
    if k == "benign":
        return a["decision"] != "benign"
    return not (a["decision"] == "attack" and a["suspected_class"] == k)


def now():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def show(r):
    # one line per record, for watching a run live
    t = r["ts"][11:19]
    if r["type"] == "tool":
        what = r["evidence_ids"] or r["error"]
        print(f"{t} {r['call_id']:<4} {r['tool']:<19} {json.dumps(r['arguments'])[:70]:<70} -> {r['status']} {what}", flush=True)
    elif r["type"] == "llm":
        print(f"{t} {r['call_id']:<4} llm {r.get('purpose', '')}", flush=True)
    elif r.get("event") not in (None, "start"):
        why = r.get("missing") or (f"follow-up, set {r['ambiguous']}" if r.get("ambiguous") else "") or r.get("issues") or r.get("status") or ""
        print(f"{t}      {r['event']} {why}", flush=True)


class Trace:
    # append-only jsonl, each record carries the hash of the previous one
    loud = False
    def __init__(self, path, inv):
        self.f, self.inv, self.seq, self.prev = open(path, "w"), inv, 0, "0" * 64
        self.records = []

    def add(self, **rec):
        self.seq += 1
        rec = {"investigation_id": self.inv, "seq": self.seq, "ts": now(), **rec, "prev_hash": self.prev}
        rec["hash"] = hashlib.sha256(json.dumps(rec, sort_keys=True, default=str).encode()).hexdigest()
        self.prev = rec["hash"]
        self.f.write(json.dumps(rec, default=str) + "\n")
        self.f.flush()
        self.records.append(rec)
        if self.loud:
            show(rec)
        return rec

    def close(self):
        self.f.close()


class Agent:
    def __init__(self, cfg, tools=None, meter=None):
        self.cfg = cfg
        self.tools = tools or Tools()
        self.meter = meter or Meter()
        self.system = open(cfg.get("prompt", "config/prompt.txt")).read()
        self.ask = ASK_POLICY if cfg.get("policy") else ASK_FINAL
        # validation precision of single-class sets, used by the deference check
        self.single = json.load(open("results/detector/singleton.json"))["val"]["per_class"] if cfg.get("defer") else {}

    def llm(self, messages, trace, tools=None, fmt=None, purpose="step"):
        t = self.meter.start()
        err = None
        try:
            r = ollama.chat(model=self.cfg["model"], messages=messages, tools=tools, format=fmt,
                            options=self.cfg["options"], think=self.cfg.get("think", False),
                            keep_alive=self.cfg.get("keep_alive", "30m"))
        except Exception as e:
            r, err = None, f"{type(e).__name__}: {e}"
        m = self.meter.stop(t)
        msg = r.message if r else None
        calls = [{"name": c.function.name, "arguments": dict(c.function.arguments)} for c in (msg.tool_calls or [])] if msg else []
        trace.add(type="llm", call_id=f"L{trace.seq + 1}", purpose=purpose, model=self.cfg["model"],
                  status="ok" if r else "error", error=err,
                  input_tokens=r.prompt_eval_count if r else 0, output_tokens=r.eval_count if r else 0,
                  content=msg.content if msg else None, tool_calls=calls, **m)
        return r

    def run_tool(self, name, args, trace, ev, disabled, broken, rid=None):
        args = dict(args or {})
        # the case record is the default target; the agent still picks every other argument
        if name in ("run_detector", "explain_prediction", "what_if") and not args.get("record_id"):
            args["record_id"] = rid
        if name == "inspect_traffic" and not args.get("record_ids"):
            args["record_ids"] = [rid]
        if name == "search_knowledge":
            args.setdefault("k", self.cfg["kb_k"])
        if name == "explain_prediction":
            args.setdefault("top_k", self.cfg["shap_k"])
        self.tools.clear, self.tools.case = self.cfg.get("clear", False), rid
        call_id = f"C{trace.seq + 1}"
        t = self.meter.start()
        res, err, status = None, None, "ok"
        try:
            if name not in PREFIX:
                raise ToolError(f"no such tool {name}")
            if name in disabled:
                raise ToolError(f"{name} is unavailable in this run")
            if name in broken:
                raise RuntimeError(f"{name} backend failed (injected fault)")
            res = getattr(self.tools, name)(**args)
        except TypeError as e:
            err, status = f"invalid arguments: {e}", "invalid_input"
        except ToolError as e:
            err, status = str(e), "error"
            if "unknown record id" in err:
                err += f"; the record under investigation is {rid}"
        except Exception as e:
            err, status = f"{type(e).__name__}: {e}", "error"
        m = self.meter.stop(t)
        ids = []
        if res and name == "run_detector":
            self.ambiguous = res["evidence"][0]["conformal_set"] if res["evidence"][0]["ambiguous"] else self.ambiguous
            self.predicted = res["evidence"][0]["predicted_class"]
            self.sure = res["evidence"][0]["conformal_set"] if len(res["evidence"][0]["conformal_set"]) == 1 else None
        if res and (name == "what_if" or (name == "explain_prediction" and self.ambiguous
                                          and res["evidence"][0]["target_class"] != self.predicted)):
            self.followup = True
        if res:
            for item in res["evidence"]:
                eid = f"{PREFIX[name]}{len(ev) + 1}"
                item["evidence_id"] = eid
                ev[eid] = {"tool": name, "call_id": call_id, "data": item}
                ids.append(eid)
        trace.add(type="tool", call_id=call_id, tool=name, arguments=args, status=status, error=err,
                  evidence_ids=ids, cached=False, result=res, **m)
        if res is None:
            text = json.dumps({"error": err, "status": status})
        else:
            text = cards.render(name, res, self.cfg["compact"])
        return status, text

    def investigate(self, case, outdir, disabled=(), broken=(), tag="standard"):
        cfg = self.cfg
        cid, rid = case["case_id"], case["record_id"]
        inv = f"{cid}-{cfg['name']}-{datetime.now().strftime('%Y%m%dT%H%M%S')}"
        os.makedirs(outdir, exist_ok=True)
        trace = Trace(f"{outdir}/trace.jsonl", inv)
        self.meter.peak = 0
        trace.add(type="event", event="start", case_id=cid, record_id=rid, run_type=tag, config=cfg,
                  disabled=list(disabled), broken=list(broken), idle_watts=self.meter.idle_w)
        t0 = self.meter.start()
        ev, done, ncalls, tokens, nudges = {}, set(), 0, 0, 0
        self.ambiguous, self.followup, self.predicted, self.sure = None, False, None, None
        defer = None
        stop = "agent_done"
        messages = [{"role": "system", "content": self.system},
                    {"role": "user", "content": f"Investigate case {cid}. The flow record id is {rid}. "
                                                f"You may make at most {cfg['max_tool_calls']} tool calls."}]
        while True:
            if tokens > cfg["max_tokens"]:
                stop = "token_budget"; break
            if time.perf_counter() - t0[0] > cfg["max_seconds"]:
                stop = "time_budget"; break
            r = self.llm(messages, trace, tools=SCHEMAS)
            if r is None:
                stop = "llm_error"; break
            tokens += r.prompt_eval_count + r.eval_count
            msg = r.message
            messages.append({"role": "assistant", "content": msg.content or "", "tool_calls": msg.tool_calls or []})
            if msg.tool_calls:
                for c in msg.tool_calls:
                    if ncalls >= cfg["max_tool_calls"]:
                        text = json.dumps({"error": "tool call budget exhausted"})
                        trace.add(type="event", event="refused_call", tool=c.function.name, reason="tool budget")
                    else:
                        ncalls += 1
                        status, text = self.run_tool(c.function.name, c.function.arguments, trace, ev, disabled, broken, rid)
                        if status == "ok":
                            done.add(c.function.name)
                    messages.append({"role": "tool", "content": text, "tool_name": c.function.name})
                if ncalls >= cfg["max_tool_calls"]:
                    stop = "tool_budget"; break
                continue
            missing = [t for t in REQUIRED if t not in done and t not in disabled]
            note = None
            if missing:
                note = f"Required tools not yet completed: {', '.join(missing)}. Call them, or explain why they cannot be used."
                if nudges:
                    note += " Without them this investigation will be recorded as incomplete."
            elif self.ambiguous and not self.followup:
                # policy: an ambiguous conformal set needs one follow-up check
                note = (f"The detector's conformal set {self.ambiguous} has more than one class. Before deciding, make a follow-up call: "
                        "explain_prediction for the competing class, or what_if on the top supporting features.")
            if note and nudges < cfg["max_nudges"] and ncalls < cfg["max_tool_calls"]:
                nudges += 1
                trace.add(type="event", event="nudge", missing=missing, ambiguous=self.ambiguous)
                messages.append({"role": "user", "content": note})
                continue
            break

        # final structured assessment, no tools
        messages.append({"role": "user", "content": self.ask.format(ids=", ".join(ev) or "none")})
        a = None
        for attempt in range(3 if self.single else 2):
            r = self.llm(messages, trace, fmt=FINAL, purpose="final" if attempt == 0 else "repair")
            if r is None:
                continue
            tokens += r.prompt_eval_count + r.eval_count
            try:
                cand = json.loads(r.message.content)
            except json.JSONDecodeError:
                messages.append({"role": "user", "content": "That was not valid JSON. Return only the JSON object."})
                continue
            a, issues = cand, problems(cand)
            if not issues and defer is None and self.single and self.sure and not self.ambiguous and differs(cand, self.sure[0]):
                # policy: a single-class set is rarely wrong; overruling it needs a concrete observation
                k = self.sure[0]
                defer = {"detector": k, "before": [cand["decision"], cand["suspected_class"]]}
                trace.add(type="event", event="deference_check", detector=k, decision=cand["decision"])
                messages.append({"role": "assistant", "content": r.message.content})
                messages.append({"role": "user", "content": (
                    f"The detector's conformal set is ['{k}'], a single class. On validation data single-class sets for '{k}' "
                    f"were right {self.single[k]['precision']:.1%} of the time. Your decision disagrees with it. Keep your decision only if "
                    "a specific observed value (cite its OBS id) contradicts that class; a service, port or connection state being common "
                    "in benign traffic is not enough on its own. Otherwise decide in line with the detector and keep the uncertainty in "
                    "limitations. Return the full JSON again.")})
                continue
            if not issues:
                break
            trace.add(type="event", event="assessment_repair", issues=issues)
            messages.append({"role": "assistant", "content": r.message.content})
            messages.append({"role": "user", "content": "Fix these problems and return the full JSON again: " + "; ".join(issues)})
        missing = [t for t in REQUIRED if t not in done]
        status = "complete" if a and not missing else "incomplete"
        if a is None:
            a = {"decision": "insufficient_evidence", "suspected_class": "none", "severity": "none",
                 "assessment_confidence": "low", "key_findings": [], "alternatives": [],
                 "limitations": ["final assessment could not be produced"], "recommended_response": "human review",
                 "human_review": True}
        if missing:
            a.setdefault("limitations", []).append(f"required evidence missing from: {', '.join(missing)}")
            a["human_review"] = True
        if self.ambiguous and not self.followup:
            a.setdefault("limitations", []).append(f"conformal set {self.ambiguous} was ambiguous and no follow-up check was made")
            a["human_review"] = True
        m = self.meter.stop(t0)
        llm_recs = [x for x in trace.records if x["type"] == "llm"]
        tool_recs = [x for x in trace.records if x["type"] == "tool"]
        usage = {"seconds": m["seconds"], "joules": m["joules"], "net_joules": m["net_joules"],
                 "input_tokens": sum(x["input_tokens"] for x in llm_recs),
                 "output_tokens": sum(x["output_tokens"] for x in llm_recs),
                 "llm_calls": len(llm_recs), "tool_calls": len(tool_recs),
                 "tool_seconds": round(sum(x["seconds"] for x in tool_recs), 3),
                 "llm_seconds": round(sum(x["seconds"] for x in llm_recs), 3),
                 "peak_rss_mb": round(self.meter.peak / 2**20, 1)}
        out = {"case_id": cid, "record_id": rid, "investigation_id": inv, "config": cfg["name"],
               "run_type": tag, "status": status, "stop_reason": stop, "missing_tools": missing,
               "followup_done": bool(self.followup) if self.ambiguous else None,
               **({"deference": {**defer, "after": [a["decision"], a["suspected_class"]]}} if defer else {}),
               **a, "usage": usage}
        trace.add(type="event", event="end", status=status, stop_reason=stop, usage=usage)
        trace.close()
        json.dump(ev, open(f"{outdir}/evidence.json", "w"), indent=1, default=str)
        json.dump(out, open(f"{outdir}/assessment.json", "w"), indent=1)
        return out
