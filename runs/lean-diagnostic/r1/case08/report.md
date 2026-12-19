# Incident report: case08

- investigation: `case08-lean-20261218T232636` (lean config, diagnostic run)
- record: `r0500917`
- **decision: insufficient_evidence**
- severity: none | assessment confidence: low | human review: yes
- status: incomplete (stop: agent_done)

## Key findings

- *observed*: The flow exhibits minimal data transfer and a very short duration, which is atypical for an attack but common in benign service interactions. [OBS1: duration=7.4e-05 (below benign p05, median 16.52, pct 0.4); src_bpp=44.0 (below benign p05, median 150.0, pct 2.0)]
- *model*: The model confidently predicts a probe with a score of 1.0 and a conformal set of ['probe'], indicating a high likelihood of a probing activity. [DET2: predicted probe; scores probe 1.0, dos 2.072e-07, bruteforce 2.706e-08; conformal set ['probe']]
- *model*: The SHAP analysis shows strong contributions from duration, conn_state=REJ, and dst_port=43446, which support the probe classification, but the low src_bpp and zero data transfer contradict typical attack patterns. [SHAP3: duration=7.4e-05 +3.834; conn_state=REJ +3.288; dst_port=43446 +3.048; src_bpp=44.0 +1.501]

## Alternative explanations

- The flow is a minimal TCP connection with no data transfer (src_bytes=0.0, dst_bytes=0.0), short duration (7.4e-05 seconds), and low bandwidth (src_bpp=44.0), which is typical of a benign service interaction such as DNS or NTP, especially when initiated by a client and rejected (conn_state=REJ) due to configuration or timeout. The benign share for proto=tcp is 0.76, indicating that TCP is common in benign traffic, and the low benign share for conn_state=REJ (0.00022) suggests such rejections are rare in normal operations, making this observation suspicious but not definitive. [OBS1: proto=tcp (benign share 0.76); service=- (benign share 0.171); conn_state=REJ (benign share 0.00022); history=Sr; dst_port=43446 (benign share 0.0); duration=7.4e-05 (below benign p05, median 16.52, pct 0.4); src_bytes=0.0 (normal); dst_bytes=0.0 (normal); src_pkts=1 (normal); dst_pkts=1 (normal); src_bpp=44.0 (below benign p05, median 150.0, pct 2.0); pkt_ratio=1.0 (normal); http_status_error=0 (normal)]
- The model predicts 'probe' with a score of 1.0, indicating high confidence, and excludes other attack classes (dos, bruteforce) with very low scores. The conformal set contains only 'probe', suggesting the model is confident in this classification. However, the model does not consider benign cases in its conformal set, which may indicate a bias or lack of training on legitimate short flows. [DET2: predicted probe; scores probe 1.0, dos 2.072e-07, bruteforce 2.706e-08; conformal set ['probe']]

## Limitations

- The search_knowledge tool is unavailable, preventing validation of what conn_state=REJ and history=Sr mean in a benign context.
- The model's prediction of 'probe' is based on features that are atypical for attacks (e.g., zero data, low bandwidth), and the benign share for conn_state=REJ is extremely low (0.00022), suggesting this may not be a typical benign flow.
- No knowledge about the specific service or protocol at dst_port=43446 is available to determine if it is a legitimate service or a probe target.
- required evidence missing from: search_knowledge

## Recommended response

Human review is required to determine whether this flow represents a legitimate service interaction or a probing attempt, especially given the conflicting evidence between minimal benign characteristics and model-based probe classification.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r0500917: 13 features; off-benign: conn_state=REJ, dst_port=43446, duration=7.4e-05, src_bpp=44.0 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted probe, set ['probe'], scores {'benign': 5.398e-09, 'bruteforce': 2.706e-08, 'dos': 2.072e-07, 'probe': 1.0, 'web': 4.127e-10} |
| SHAP3 | explain_prediction | C7 | SHAP for probe (raw log-odds): duration +3.834, conn_state +3.288, dst_port +3.048, src_bpp +1.501, src_bytes +0.505 |

## Validation

- hash chain intact: True
- required tools completed: False (missing ['search_knowledge'])
- cited evidence ids resolving: 5/5
- claims flagged by the automatic check: 0/5
- failed tool calls kept in trace: 2
- follow-up on ambiguous conformal set: not needed
- overall valid: False

## Resources

200.944 s, 7 llm calls, 5 tool calls, 10864 input / 1520 output tokens, 4941.257 J package energy (3976.826 J above idle), peak rss 3719.1 MB
