# Incident report: case04

- investigation: `case04-lean-20261218T231620` (lean config, diagnostic run)
- record: `r0963527`
- **decision: attack**, suspected class **dos**
- severity: medium | assessment confidence: medium | human review: yes
- status: incomplete (stop: agent_done)

## Key findings

- *model*: The detector predicts a dos attack with high confidence. [DET2: predicted dos; scores dos 1.0, benign 1.766e-06]
- *observed*: The flow exhibits atypical benign characteristics, including a very short duration and low src_bpp. [OBS1: duration=4.4e-05 (below benign p05, median 16.52, pct 0.2), OBS1: src_bpp=40.0 (below benign p05, median 150.0, pct 1.0)]
- *model*: The SHAP explanation shows strong negative contributions from conn_state=REJ and short duration, which are atypical for benign flows. [SHAP3: conn_state=REJ -0.8524, SHAP3: duration=4.4e-05 -0.5993]
- *observed*: The dst_port=123 is a known benign service port (NTP), but its presence is not sufficient to override the detector's prediction. [OBS1: dst_port=123 (benign share 0.00176), SHAP3: dst_port=123 +0.4346]

## Alternative explanations

- dst_port=123 is a known port for NTP, a benign service. The positive SHAP contribution suggests this feature supports the benign interpretation, indicating the flow may be a legitimate service request rather than an attack. [OBS1: dst_port=123 (benign share 0.00176), SHAP3: dst_port=123 +0.4346]

## Limitations

- The search_knowledge tool is unavailable, so we cannot verify the security interpretation of conn_state=REJ and dst_port=123 in a benign context.
- The detector's conformal set is ['dos'], which excludes benign, but the observed features (e.g., dst_port=123) suggest a benign service, creating a conflict between model and observed behavior.
- required evidence missing from: search_knowledge

## Recommended response

Block the flow or initiate DoS mitigation based on the detector's prediction, as the model and observed features align with a DoS attack despite a benign service port.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r0963527: 13 features; off-benign: conn_state=REJ, dst_port=123, duration=4.4e-05, src_bpp=40.0 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted dos, set ['dos'], scores {'benign': 1.766e-06, 'bruteforce': 1.339e-07, 'dos': 1.0, 'probe': 2.544e-07, 'web': 2.92e-08} |
| SHAP3 | explain_prediction | C7 | SHAP for benign (raw log-odds): conn_state -0.8524, duration -0.5993, src_bpp -0.5088, dst_port +0.4346, dst_bpp -0.3227 |

## Validation

- hash chain intact: True
- required tools completed: False (missing ['search_knowledge'])
- cited evidence ids resolving: 9/9
- claims flagged by the automatic check: 0/5
- failed tool calls kept in trace: 2
- follow-up on ambiguous conformal set: not needed
- overall valid: False

## Resources

142.717 s, 7 llm calls, 5 tool calls, 10698 input / 1079 output tokens, 3540.485 J package energy (2855.514 J above idle), peak rss 7065.1 MB
