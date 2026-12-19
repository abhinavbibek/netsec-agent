# Incident report: case10

- investigation: `case10-lean-20261218T233207` (lean config, diagnostic run)
- record: `r0441690`
- **decision: insufficient_evidence**
- severity: none | assessment confidence: low | human review: yes
- status: incomplete (stop: agent_done)

## Key findings

- *observed*: The observed connection is a standard SSL session with normal duration and no errors. [OBS1: proto=tcp; service=ssl; conn_state=SF; history=ShADTadtfFrrr; dst_port=443; duration=16.33; src_bytes=375.0; dst_bytes=3891.0; src_pkts=22; dst_pkts=38; src_bpp=75.27; pkt_ratio=1.727; http_status_error=0]
- *model*: The model predicts bruteforce with high confidence (score 0.8913) and excludes benign (score 0.0001379), but the SHAP explanation for benign shows minimal support. [DET2: predicted bruteforce; scores bruteforce 0.8913, dos 0.1086, benign 0.0001379; conformal set ['bruteforce'], SHAP3: shap for benign (raw log-odds, base -5.987, total -7.774): r_rst=3 -1.748; duration=16.33 -0.7183; dst_port=443 +0.5066; http_status_error=0 +0.4818; byte_ratio=10.35 -0.4139]
- *knowledge*: The benign reference for conn_state=SF and service=ssl indicates normal behavior, and no attack indicators are present. [OBS1: conn_state=SF (benign share 0.844), service=ssl (benign share 0.119)]

## Alternative explanations

- A standard SSL connection with normal duration and no errors is typical for benign traffic. The SHAP contributions show minimal support for benign, but the observed values align with expected behavior for a legitimate HTTPS session. The high benign share for conn_state=SF indicates this is a normal connection state, not a sign of attack. [OBS1: service=ssl (benign share 0.119), conn_state=SF (benign share 0.844), SHAP3: r_rst=3 -1.748; duration=16.33 -0.7183; dst_port=443 +0.5066; http_status_error=0 +0.4818; byte_ratio=10.35 -0.4139]

## Limitations

- The search_knowledge tool is unavailable, so no knowledge passage confirms or contradicts the model's prediction.
- The SHAP explanation for benign is weak, with only minor contributions, and does not reflect real-world causality.
- The detector's high score for bruteforce is not supported by any observed feature that aligns with known bruteforce patterns (e.g., repeated login attempts, high packet rate, error codes).
- required evidence missing from: search_knowledge

## Recommended response

Human review is required to validate whether the model's prediction is justified by actual attack indicators. Without observable signs of brute-force attempts (e.g., repeated failed logins, high packet rate, error codes), the prediction lacks real-world grounding.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r0441690: 13 features; off-benign: none |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted bruteforce, set ['bruteforce'], scores {'benign': 0.0001379, 'bruteforce': 0.8913, 'dos': 0.1086, 'probe': 4.273e-06, 'web': 4.105e-06} |
| SHAP3 | explain_prediction | C7 | SHAP for benign (raw log-odds): r_rst -1.748, duration -0.7183, dst_port +0.5066, http_status_error +0.4818, byte_ratio -0.4139 |

## Validation

- hash chain intact: True
- required tools completed: False (missing ['search_knowledge'])
- cited evidence ids resolving: 6/6
- claims flagged by the automatic check: 1/4
- failed tool calls kept in trace: 2
- follow-up on ambiguous conformal set: not needed
- overall valid: False

## Resources

161.315 s, 7 llm calls, 5 tool calls, 10525 input / 1254 output tokens, 3998.942 J package energy (3224.713 J above idle), peak rss 4006.0 MB
