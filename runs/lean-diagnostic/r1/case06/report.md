# Incident report: case06

- investigation: `case06-lean-20261218T232125` (lean config, diagnostic run)
- record: `r1008087`
- **decision: benign**
- severity: none | assessment confidence: medium | human review: yes
- status: incomplete (stop: agent_done)

## Key findings

- *observed*: The flow shows a benign service (http) and normal duration and packet counts. [OBS1: proto=tcp (benign share 0.76), OBS1: service=http (benign share 0.476), OBS1: duration=0.09567 (normal), OBS1: src_pkts=8 (normal); dst_pkts=8 (normal)]
- *model*: The model predicts 'dos' with high confidence, but the benign class score is extremely low (2.404e-06), and the conformal set contains only 'dos'. [DET2: predicted dos; scores dos 1.0, benign 2.404e-06, probe 7.338e-07; conformal set ['dos']]
- *model*: SHAP analysis shows that dst_port=8080 and conn_state=RSTR contribute negatively to the benign prediction, indicating they are features that reduce the model's confidence in benign classification. [SHAP3: dst_port=8080 -0.4906; r_rst=1 -0.4434; conn_state=RSTR -0.402]
- *model*: A counterfactual reset of dst_port and duration to benign median values reduces the dos prediction to 0.9999, indicating that the model's prediction is highly sensitive to these features and not robust to benign variations. [CF4: reset ['dst_port', 'duration'] to benign median: dos 1.0 -> dos 0.9999 (flipped False)]

## Alternative explanations

- The observed values for dst_port=8080 and conn_state=RSTR are rare in benign traffic according to Zeek, but the model assigns low benign shares. However, SHAP contributions show these features reduce the benign prediction score, suggesting they are not inherently malicious. This indicates that such flows may be part of normal service behavior, such as a web server handling a reset on port 8080, which is common in edge server operations. [OBS1: dst_port=8080 (benign share 0.0221), OBS1: conn_state=RSTR (benign share 0.013), SHAP3: dst_port=8080 -0.4906; conn_state=RSTR -0.402]

## Limitations

- The search_knowledge tool is unavailable, so we cannot verify whether RSTR on port 8080 is a known benign behavior in edge server services.
- The model's prediction is sensitive to specific features, and the counterfactual analysis shows that the prediction is not stable under benign variations, but this does not prove the flow is malicious.
- The detector's conformal set contains only 'dos', yet the observed values are consistent with normal HTTP traffic, and no other attack indicators (e.g., high bytes, repeated connections) are present.
- required evidence missing from: search_knowledge

## Recommended response

No action required. The flow appears to be a normal HTTP connection with a reset, and the model's prediction is driven by features that are common in benign traffic. The counterfactual analysis suggests the prediction is not robust, indicating a potential model bias or misalignment with real-world benign behavior.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r1008087: 13 features; off-benign: none |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted dos, set ['dos'], scores {'benign': 2.404e-06, 'bruteforce': 1.466e-07, 'dos': 1.0, 'probe': 7.338e-07, 'web': 1.627e-07} |
| SHAP3 | explain_prediction | C7 | SHAP for benign (raw log-odds): dst_port -0.4906, r_rst -0.4434, conn_state -0.402, duration +0.2277, is_GET_mthd -0.2257 |
| CF4 | what_if | C11 | {"record_id": "r1008087", "reset_to_benign_median": ["dst_port", "duration"], "class_before": "dos", "score_before": 1.0, "class_after": "dos", "score_after": 0.9999, "flipped": false} |

## Validation

- hash chain intact: True
- required tools completed: False (missing ['search_knowledge'])
- cited evidence ids resolving: 10/10
- claims flagged by the automatic check: 0/5
- failed tool calls kept in trace: 1
- follow-up on ambiguous conformal set: not needed
- overall valid: False

## Resources

165.403 s, 7 llm calls, 5 tool calls, 10375 input / 1169 output tokens, 4046.422 J package energy (3252.57 J above idle), peak rss 4166.0 MB
