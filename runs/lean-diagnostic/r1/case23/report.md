# Incident report: case23

- investigation: `case23-lean-20261219T000620` (lean config, diagnostic run)
- record: `r0431317`
- **decision: insufficient_evidence**
- severity: none | assessment confidence: low | human review: yes
- status: incomplete (stop: agent_done)

## Key findings

- *observed*: The observed behavior matches a benign service flow. [OBS1, SHAP4]
- *model*: The model assigns significant support to the benign class, with SHAP4 showing strong contributions from conn_state=SF, dst_port=3478, and duration=0.1374. [SHAP4]
- *model*: The detector's conformal set includes both benign and bruteforce, indicating uncertainty and inability to rule out benign activity. [DET2]
- *model*: The SHAP3 explanation for bruteforce is less compelling, as features like src_bpp=68.0 and dst_port=3478 are within normal ranges and not indicative of brute-force attempts. [SHAP3]
- *observed*: No evidence of malicious behavior (e.g., repeated failed attempts, high packet rate, or abnormal payloads) is present. [OBS1]

## Alternative explanations

- The flow shows conn_state=SF, dst_port=3478, and duration=0.1374, which are consistent with normal UDP traffic. SHAP4 indicates strong support for the benign class, with contributions from conn_state=SF, dst_port=3478, and duration=0.1374—features typical of legitimate STUN service usage in VoIP or peer-to-peer applications. This suggests the flow is benign, not an attack. [OBS1, SHAP4]

## Limitations

- The search_knowledge tool is unavailable, preventing verification of the benign service associated with dst_port=3478.
- The detector's conformal set includes benign, so the model cannot confirm an attack.
- SHAP contributions do not establish real-world causality; they reflect model behavior, not actual attack mechanisms.
- required evidence missing from: search_knowledge

## Recommended response

Human review is required to confirm whether the flow corresponds to a legitimate STUN service or an anomalous behavior. Without knowledge of the service at dst_port=3478, the benign interpretation remains speculative.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r0431317: 13 features; off-benign: none |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted bruteforce, set ['benign', 'bruteforce'], scores {'benign': 0.3246, 'bruteforce': 0.4854, 'dos': 0.03639, 'probe': 0.08881, 'web': 0.06482} |
| SHAP3 | explain_prediction | C7 | SHAP for bruteforce (raw log-odds): src_bpp +1.315, dst_port +1.16, conn_state +0.7912, duration +0.7062, http_status_error +0.6115 |
| SHAP4 | explain_prediction | C13 | SHAP for benign (raw log-odds): conn_state +0.8641, dst_port +0.7263, duration +0.5816, dst_bpp +0.4735, http_status_error +0.4449 |

## Validation

- hash chain intact: True
- required tools completed: False (missing ['search_knowledge'])
- cited evidence ids resolving: 8/8
- claims flagged by the automatic check: 0/6
- failed tool calls kept in trace: 1
- follow-up on ambiguous conformal set: True
- overall valid: False

## Resources

177.647 s, 8 llm calls, 5 tool calls, 13493 input / 1224 output tokens, 4401.216 J package energy (3548.601 J above idle), peak rss 8287.5 MB
