import json, re
import numpy as np
import pandas as pd
import lightgbm as lgb
from rank_bm25 import BM25Okapi
from ids import feats as F

POOL = "data/proc/pool.parquet"   # held-out features only, no label columns
REF = "data/proc/benign_ref.json"
KB = "kb/passages.jsonl"

# what an analyst looks at first when no features are asked for
DEFAULT = ["proto", "service", "conn_state", "history", "dst_port", "duration", "src_bytes",
           "dst_bytes", "src_pkts", "dst_pkts", "src_bpp", "pkt_ratio", "http_status_error"]


# clear mode: say what codes and scores mean, wording from kb passages zeek-conn-1..4
STATE = {"S0": "connection attempt seen, no reply", "S1": "connection established, not terminated",
         "SF": "normal establishment and termination", "REJ": "connection attempt rejected",
         "S2": "established, close attempt by originator seen, no reply from responder",
         "S3": "established, close attempt by responder seen, no reply from originator",
         "RSTO": "connection established, originator aborted (sent a RST)", "RSTR": "responder sent a RST",
         "RSTOS0": "originator sent a SYN followed by a RST, never saw a SYN-ACK",
         "RSTRH": "responder sent a SYN-ACK followed by a RST, never saw a SYN",
         "SH": "originator sent a SYN followed by a FIN, never saw a SYN-ACK (half open)",
         "SHR": "responder sent a SYN-ACK followed by a FIN, never saw a SYN",
         "OTH": "no SYN seen, just midstream traffic"}
LETTER = {"s": "SYN", "h": "SYN-ACK", "a": "pure ACK", "d": "payload", "f": "FIN", "r": "RST",
          "c": "bad checksum", "g": "content gap", "t": "retransmitted payload", "w": "zero window",
          "i": "inconsistent packet", "q": "multi-flag packet", "x": "analysis partial"}
UDP_ONLY = {"zeek-conn-6", "rfc1035-1", "rfc6762-1", "rfc5905-1"}
TCP_ONLY = {"rfc4987-1", "rfc4987-2", "imperva-slowloris-1", "owasp-sqli-1", "owasp-xss-1", "owasp-forced-1"}


def history(h):
    out = []
    for ch in str(h):
        if ch == "^":
            out.append("direction flipped by Zeek")
        elif ch.lower() in LETTER:
            out.append(("originator " if ch.isupper() else "responder ") + LETTER[ch.lower()])
    return ", ".join(out) if out else "no history"


def share(s):
    w = "rare" if s < 0.01 else "uncommon" if s < 0.10 else "common"
    return f"{w} in benign traffic ({s * 100:.1f}% of benign flows)"


class ToolError(Exception):
    pass


def rnd(x, k=4):
    if isinstance(x, (float, np.floating)):
        return float(f"{x:.{k}g}")
    if isinstance(x, np.integer):
        return int(x)
    return x


class Tools:
    def __init__(self):
        self.meta = json.load(open("models/meta.json"))
        self.model = lgb.Booster(model_file="models/lgbm.txt")
        self.classes = self.meta["classes"]
        self.ref = json.load(open(REF))
        self.pool = pd.read_parquet(POOL).set_index("rid")
        assert not set(F.LABELS + ["y", "y6", "subtype", "n"]) & set(self.pool.columns)
        self.kb = [json.loads(l) for l in open(KB)]
        self.bm25 = BM25Okapi([self.tok(p["title"] + " " + p["text"]) for p in self.kb])
        self.clear, self.case = False, None   # set by the harness per call

    @staticmethod
    def tok(s):
        return re.findall(r"[a-z0-9]+", s.lower())

    def row(self, rid):
        if not isinstance(rid, str) or rid not in self.pool.index:
            raise ToolError(f"unknown record id {rid!r}")
        return self.pool.loc[[rid]]

    def X(self, df):
        X = df[F.FEATURES].copy()
        for c in F.CAT:
            X[c] = pd.Categorical(X[c].astype(str), categories=self.meta["cats"][c])
        return X

    def pct(self, col, v):
        q = self.ref["num"][col]["q"]
        return round(float(np.interp(v, q, np.linspace(0, 100, 101))), 1)

    # tool 1
    def inspect_traffic(self, record_ids, features=None):
        if isinstance(record_ids, str):
            record_ids = [record_ids]
        if not record_ids or len(record_ids) > 5:
            raise ToolError("give 1 to 5 record ids")
        feats = features or DEFAULT
        bad = [f for f in feats if f not in F.FEATURES + ["history"]]
        if bad:
            raise ToolError(f"unknown features {bad}; omit features for the default set or use names such as "
                            "duration, src_bytes, dst_bytes, src_pkts, conn_state, history, service, dst_port, src_bpp")
        out = []
        for rid in record_ids:
            r = self.row(rid).iloc[0]
            obs = []
            for f in feats:
                v = r[f]
                if f in self.ref["num"] and f not in self.ref["cat"]:
                    s = self.ref["num"][f]
                    p = self.pct(f, float(v))
                    flag = "above benign p95" if v > s["p95"] else "below benign p05" if v < s["p05"] else "within benign p05-p95"
                    obs.append({"feature": f, "value": rnd(v), "benign_median": rnd(s["median"]),
                                "benign_p05": rnd(s["p05"]), "benign_p95": rnd(s["p95"]),
                                "benign_percentile": p, "flag": flag})
                elif f in self.ref["cat"]:
                    share = self.ref["cat"][f].get(str(v), 0.0)
                    obs.append({"feature": f, "value": str(v), "benign_share": rnd(share, 3),
                                "flag": "rare in benign" if share < 0.01 else "common in benign"})
                else:
                    obs.append({"feature": f, "value": str(v)})
            item = {"record_id": rid, "observations": obs}
            if self.clear:
                self.explain_obs(r, obs)
                item["reading"] = self.read_obs(r)
            out.append(item)
        return {"evidence": out, "reference": f"benign training split, n={self.ref['n']}"}

    def explain_obs(self, r, obs):
        for o in obs:
            if o["feature"] == "conn_state" and o["value"] in STATE:
                o["meaning"] = STATE[o["value"]]
            if o["feature"] == "history":
                o["meaning"] = history(o["value"])
            if "benign_share" in o:
                o["flag"] = share(o["benign_share"])
            if "benign_percentile" in o:
                o["flag"] = o["flag"].replace("p05", "5th percentile").replace("p95", "95th percentile")

    def read_obs(self, r):
        s = [f"protocol {r['proto']}"]
        if float(r["src_bytes"]) == 0 and float(r["dst_bytes"]) == 0:
            s.append("no payload bytes in either direction")
        if str(r["conn_state"]) in STATE:
            s.append(f"conn_state {r['conn_state']}: {STATE[str(r['conn_state'])]}")
        return "; ".join(s)

    # tool 2
    def run_detector(self, record_id):
        p = self.model.predict(self.X(self.row(record_id)))[0]
        q = self.meta["qhat"]
        cs = [c for c, pi in zip(self.classes, p) if pi >= 1 - q[c]]
        top = self.classes[int(p.argmax())]
        return {"evidence": [{"record_id": record_id, "model_id": self.meta["model_id"],
                              "predicted_class": top, "class_scores": {c: rnd(v) for c, v in zip(self.classes, p)},
                              "conformal_set": cs, "conformal_alpha": self.meta["alpha"],
                              "ambiguous": len(cs) != 1} | ({"reading": self.read_det(p, top, cs)} if self.clear else {})]}

    def read_det(self, p, top, cs):
        o = np.argsort(-p)
        a, b = self.classes[o[0]], self.classes[o[1]]
        s = f"{a} is the top class with {p[o[0]]:.2f}, {p[o[0]] - p[o[1]]:.2f} ahead of {b} ({p[o[1]]:.2f})"
        if len(cs) == 1:
            return s + f"; the conformal set has one class ({cs[0]}), so the detector is confident"
        return s + f"; the conformal set has {len(cs)} classes {cs}, so the detector is unsure between them"

    # tool 3
    def explain_prediction(self, record_id, target_class=None, top_k=8):
        X = self.X(self.row(record_id))
        p = self.model.predict(X)[0]
        target = target_class or self.classes[int(p.argmax())]
        if target not in self.classes:
            raise ToolError(f"target_class must be one of {self.classes}")
        k = self.classes.index(target)
        nf = len(F.FEATURES)
        phi = self.model.predict(X, pred_contrib=True)[0].reshape(len(self.classes), nf + 1)[k]
        order = np.argsort(-np.abs(phi[:nf]))[:int(top_k)]
        contrib = [{"feature": F.FEATURES[i], "value": rnd(X.iloc[0, i]) if F.FEATURES[i] not in F.CAT else str(X.iloc[0, i]),
                    "shap": rnd(phi[i]), "effect": "supports" if phi[i] > 0 else "opposes"} for i in order]
        return {"evidence": [{"record_id": record_id, "target_class": target, "method": "TreeSHAP (lightgbm pred_contrib)",
                              "output_scale": "raw multiclass log-odds (softmax margin) for target_class",
                              "base_value": rnd(phi[nf]), "raw_score": rnd(phi.sum()),
                              "predicted_class": self.classes[int(p.argmax())], "contributions": contrib}
                             | ({"reading": self.read_shap(target, p, contrib)} if self.clear else {})]}

    def read_shap(self, target, p, contrib):
        up = [c["feature"] for c in contrib if c["shap"] > 0]
        down = [c["feature"] for c in contrib if c["shap"] <= 0]
        rank = int((p > p[self.classes.index(target)]).sum()) + 1
        return (f"explains {target}, which has score {p[self.classes.index(target)]:.2f} (rank {rank} of {len(p)}); "
                f"values are log-odds, so their sign matters, not their size alone; "
                f"pushing towards {target}: {', '.join(up) or 'none'}; pushing away: {', '.join(down) or 'none'}")

    # tool 4
    def search_knowledge(self, query, k=3):
        if not isinstance(query, str) or len(query.strip()) < 3:
            raise ToolError("query too short")
        s = self.bm25.get_scores(self.tok(query))
        idx = [i for i in np.argsort(-s)[:int(k)] if s[i] > 0]
        if not idx:
            raise ToolError("no passage matched the query")
        return {"evidence": [{"passage_id": self.kb[i]["pid"], "title": self.kb[i]["title"],
                              "source": self.kb[i]["source"], "url": self.kb[i]["url"],
                              "bm25": rnd(s[i], 3), "text": self.kb[i]["text"]} | self.scope(self.kb[i]["pid"]) for i in idx]}

    def scope(self, pid):
        # clear mode: warn when a passage is about the other transport protocol
        if not self.clear or self.case is None:
            return {}
        proto = str(self.row(self.case).iloc[0]["proto"]).upper()
        about = "UDP" if pid in UDP_ONLY else "TCP" if pid in TCP_ONLY else None
        if about and about != proto:
            return {"note": f"this passage is about {about} traffic; the flow under investigation is {proto}"}
        return {}

    # tool 5, optional: does the prediction survive if features go back to benign medians
    def what_if(self, record_id, features):
        if isinstance(features, str):
            features = [features]
        features = [f for f in features if f in self.ref["num"]][:5]
        if not features:
            raise ToolError("give 1 to 5 numeric feature names")
        X = self.X(self.row(record_id))
        before = self.model.predict(X)[0]
        X2 = X.copy()
        for f in features:
            X2[f] = self.ref["num"][f]["median"]
        after = self.model.predict(X2)[0]
        b, a = self.classes[int(before.argmax())], self.classes[int(after.argmax())]
        return {"evidence": [{"record_id": record_id, "reset_to_benign_median": features,
                              "class_before": b, "score_before": rnd(before.max()),
                              "class_after": a, "score_after": rnd(after.max()),
                              "flipped": a != b}]}


PREFIX = {"inspect_traffic": "OBS", "run_detector": "DET", "explain_prediction": "SHAP",
          "search_knowledge": "KB", "what_if": "CF"}

SCHEMAS = [
    {"type": "function", "function": {
        "name": "inspect_traffic",
        "description": "Retrieve flow records and compare their observed feature values with the benign reference (training split). Returns values, benign median/p05/p95 and percentile.",
        "parameters": {"type": "object", "properties": {
            "record_ids": {"type": "array", "items": {"type": "string"}, "description": "1-5 record ids, default: the case record"},
            "features": {"type": "array", "items": {"type": "string"}, "description": "optional feature names; default is a standard set"}},
            "required": ["record_ids"]}}},
    {"type": "function", "function": {
        "name": "run_detector",
        "description": "Run the trained intrusion detector on one record. Returns predicted class, class scores, conformal prediction set (classes not ruled out at 98% coverage) and model id.",
        "parameters": {"type": "object", "properties": {"record_id": {"type": "string"}}, "required": ["record_id"]}}},
    {"type": "function", "function": {
        "name": "explain_prediction",
        "description": "Local TreeSHAP explanation for one record and one target class. Returns features, values and their contributions (raw log-odds) supporting or opposing that class.",
        "parameters": {"type": "object", "properties": {
            "record_id": {"type": "string"},
            "target_class": {"type": "string", "enum": ["benign", "bruteforce", "dos", "probe", "web"], "description": "default: predicted class"},
            "top_k": {"type": "integer", "description": "number of features, default 8"}},
            "required": ["record_id"]}}},
    {"type": "function", "function": {
        "name": "search_knowledge",
        "description": "Search the local security knowledge collection (MITRE ATT&CK, IETF RFCs, Zeek docs, OWASP, CISA, NIST). Returns passages with passage ids, titles and URLs.",
        "parameters": {"type": "object", "properties": {
            "query": {"type": "string"}, "k": {"type": "integer", "description": "passages, default 3"}},
            "required": ["query"]}}},
    {"type": "function", "function": {
        "name": "what_if",
        "description": "Counterfactual check: reset up to 5 numeric features to their benign median and re-run the detector, to test whether those features drive the prediction.",
        "parameters": {"type": "object", "properties": {
            "record_id": {"type": "string"},
            "features": {"type": "array", "items": {"type": "string"}}},
            "required": ["record_id", "features"]}}},
]
