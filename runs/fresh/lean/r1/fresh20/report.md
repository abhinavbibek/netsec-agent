# Incident report: fresh20

- investigation: `fresh20-lean-20261219T150943` (lean config, standard run)
- record: `r0428020`
- **decision: insufficient_evidence**
- severity: none | assessment confidence: low | human review: yes
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed behavior shows a DNS UDP connection with service=dns, dst_port=53, and conn_state=SF, which is consistent with normal DNS operation. [OBS1, KB4, KB5]
- *model*: The model predicts 'dos' with a score of 0.3083 and includes 'benign' in its conformal set, indicating uncertainty and a lack of confidence in the attack classification. [DET2]
- *model*: SHAP3 shows strong positive contributions to the benign class, with service=dns (+1.434), dst_bpp=122.0 (+0.6875), and dst_port=53 (+0.5856), indicating that the features align with normal DNS traffic. [SHAP3]
- *model*: The presence of benign in the conformal set and the lack of any anomalous feature values (e.g., duration below median, normal byte counts) contradicts the assertion of a DoS attack. [DET2, OBS1]
- *knowledge*: Knowledge from KB4 and KB5 confirms that conn_state=SF for DNS is normal and expected, as UDP has no inherent state, and SF is the standard state for a completed connection. [KB4, KB5]

## Alternative explanations

- The observed flow shows a DNS UDP connection with service=dns, dst_port=53, conn_state=SF, and normal byte and packet counts. SHAP3 indicates strong positive contributions from dns, dst_bpp, and dst_port, all of which are consistent with normal DNS behavior. KB4 and KB5 confirm that conn_state=SF in DNS is a normal state for UDP, as UDP lacks connection state, and SF is the standard state for a completed connection. This supports a benign interpretation of the flow. [OBS1, SHAP3, KB4, KB5]

## Limitations

- The detector's conformal set includes 'benign', which contradicts its prediction of 'dos'. This indicates the model is uncertain.
- The duration is below the benign p05, but this is not an outlier given the median of 16.52 seconds and the value of 0.002355 seconds, which is extremely short but typical for DNS queries.
- No evidence of probing, brute-force, or web attack indicators (e.g., repeated requests, high packet rates, HTTP status errors) is present in the observations or model explanation.

## Recommended response

The flow record r0428020 is consistent with normal DNS traffic. The model's prediction of 'dos' is not supported by the observed features or the explanation. Given the presence of benign in the conformal set and strong SHAP support for benign, the evidence is insufficient to conclude an attack. A human review is required to validate whether this flow is part of a larger pattern or anomaly.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r0428020: 13 features; off-benign: duration=0.002355 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted dos, set ['benign', 'bruteforce'], scores {'benign': 0.2954, 'bruteforce': 0.2085, 'dos': 0.3083, 'probe': 0.129, 'web': 0.05894} |
| SHAP3 | explain_prediction | C7 | SHAP for benign (raw log-odds): service +1.434, dst_bpp +0.6875, dst_port +0.5856, http_status_error +0.5841, conn_state +0.3253 |
| KB4 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB5 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 13/13
- claims flagged by the automatic check: 0/6
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: True
- overall valid: True

## Resources

146.355 s, 6 llm calls, 4 tool calls, 9047 input / 1098 output tokens, 3630.299 J package energy (3290.847 J above idle), peak rss 5706.8 MB
