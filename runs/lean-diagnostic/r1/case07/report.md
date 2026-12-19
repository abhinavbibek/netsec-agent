# Incident report: case07

- investigation: `case07-lean-20261218T232412` (lean config, diagnostic run)
- record: `r1277734`
- **decision: insufficient_evidence**
- severity: none | assessment confidence: low | human review: yes
- status: incomplete (stop: agent_done)

## Key findings

- *observed*: The flow shows a connection state of S1 and destination port 443, which are common in benign HTTPS traffic. [OBS1, SHAP3]
- *model*: The model predicts a 'dos' attack with a score of 0.9511, and the conformal set is ['dos'], indicating high confidence in the attack classification. [DET2]
- *model*: SHAP contributions show strong support for the benign class from src_bpp=52.0 (+0.8416), conn_state=S1 (+0.6444), and dst_port=443 (+0.6118), indicating that the model attributes the benign explanation to these features. [SHAP3]
- *knowledge*: The absence of knowledge about Zeek conn_state=S1 and dst_port=443 in benign contexts prevents confirmation of whether these features are indicative of benign or attack behavior. []

## Alternative explanations

- The observed values for service, conn_state, and dst_port are all within benign reference shares, suggesting this flow may represent normal HTTPS traffic from a benign service, such as a web server or edge service. [OBS1: service=- (benign share 0.171), conn_state=S1 (benign share 0.0519), dst_port=443 (benign share 0.186)]

## Limitations

- The search_knowledge tool failed to return any results for queries about Zeek conn_state=S1 and dst_port=443 in benign contexts, preventing validation of whether these features are typical of benign traffic.
- The model's prediction of 'dos' is high-confidence, but SHAP contributions favor benign, creating a conflict between model behavior and real-world interpretation.
- The flow has no data transfer (src_bytes=0.0, dst_bytes=0.0), which may be consistent with a DoS probe, but this is not confirmed by any evidence or knowledge.
- required evidence missing from: search_knowledge

## Recommended response

Human review is required to validate whether conn_state=S1 and dst_port=443 in this context are indicative of benign or attack behavior, especially given the absence of knowledge support and conflicting model explanations.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r1277734: 13 features; off-benign: none |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted dos, set ['dos'], scores {'benign': 0.04886, 'bruteforce': 1.579e-06, 'dos': 0.9511, 'probe': 1.556e-07, 'web': 2.927e-07} |
| SHAP3 | explain_prediction | C7 | SHAP for benign (raw log-odds): src_bpp +0.8416, conn_state +0.6444, dst_port +0.6118, dst_bpp +0.3475, pkt_ratio +0.3447 |

## Validation

- hash chain intact: True
- required tools completed: False (missing ['search_knowledge'])
- cited evidence ids resolving: 5/5
- claims flagged by the automatic check: 1/5
- failed tool calls kept in trace: 2
- follow-up on ambiguous conformal set: not needed
- overall valid: False

## Resources

141.776 s, 7 llm calls, 5 tool calls, 10416 input / 1015 output tokens, 3457.074 J package energy (2776.621 J above idle), peak rss 3388.4 MB
