# Incident report: case01

- investigation: `case01-lean-20261218T231001` (lean config, diagnostic run)
- record: `r1595575`
- **decision: benign**
- severity: none | assessment confidence: high | human review: yes
- status: incomplete (stop: agent_done)

## Key findings

- *observed*: The observed behaviour matches known benign HTTP traffic patterns. [OBS1: service=http (benign share 0.476); conn_state=SF (benign share 0.844); dst_port=80 (benign share 0.477)]
- *model*: The model predicts benign with full confidence and excludes all attack classes. [DET2: predicted benign; scores benign 1.0, bruteforce 8.523e-07, web 2.321e-07; conformal set ['benign']]
- *model*: The SHAP explanation supports benign through high contributions from HTTP-related features. [SHAP3: http_trans_depth=20 +4.745; dst_bpp=1708.0 +1.54; files_total_bytes=10290.0 +1.148; byte_ratio=31.5 +1.13; dst_bytes=1418000.0 +0.5116]

## Alternative explanations

- The observed values for service, connection state, and destination port are all consistent with normal HTTP traffic, which is a benign service. The high benign share (0.844 for conn_state) suggests the flow is part of legitimate, expected traffic. [OBS1: service=http (benign share 0.476); conn_state=SF (benign share 0.844); dst_port=80 (benign share 0.477)]
- The detector assigns a score of 1.0 to benign and negligible scores to attack classes (bruteforce and web), with no other class in the conformal set. This indicates the model is confident in the benign classification and does not detect any attack signature. [DET2: scores benign 1.0, bruteforce 8.523e-07, web 2.321e-07; conformal set ['benign']]

## Limitations

- The detector's conformal set contains only benign, but no evidence of attack is present in the traffic or model scores.
- No knowledge passage (KB) was queried, so the mechanism of HTTP traffic or SF state is not validated against known attack patterns.
- required evidence missing from: search_knowledge

## Recommended response

No action required; this flow is consistent with normal, benign HTTP traffic.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C7 | r1595575: 13 features; off-benign: none |
| DET2 | run_detector | C9 | lgbm-5c-c170d7ef predicted benign, set ['benign'], scores {'benign': 1.0, 'bruteforce': 8.523e-07, 'dos': 2.765e-08, 'probe': 2.799e-09, 'web': 2.321e-07} |
| SHAP3 | explain_prediction | C11 | SHAP for benign (raw log-odds): http_trans_depth +4.745, dst_bpp +1.54, files_total_bytes +1.148, byte_ratio +1.13, dst_bytes +0.5116 |

## Validation

- hash chain intact: True
- required tools completed: False (missing ['search_knowledge'])
- cited evidence ids resolving: 5/5
- claims flagged by the automatic check: 0/5
- failed tool calls kept in trace: 2
- follow-up on ambiguous conformal set: not needed
- overall valid: False

## Resources

131.306 s, 7 llm calls, 5 tool calls, 10428 input / 979 output tokens, 3278.725 J package energy (2648.521 J above idle), peak rss 8344.5 MB
