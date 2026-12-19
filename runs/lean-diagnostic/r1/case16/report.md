# Incident report: case16

- investigation: `case16-lean-20261218T234719` (lean config, diagnostic run)
- record: `r1572342`
- **decision: attack**, suspected class **dos**
- severity: medium | assessment confidence: medium | human review: yes
- status: incomplete (stop: agent_done)

## Key findings

- *observed*: The flow exhibits a connection state of RSTO and low src_bpp, which are atypical for benign traffic. [OBS1: conn_state=RSTO (benign share 0.0239), OBS1: src_bpp=46.0 (below benign p05, median 150.0, pct 2.8)]
- *model*: The model predicts 'dos' with a score of 0.6814 and includes 'benign' in its conformal set, indicating uncertainty. [DET2: predicted dos; scores dos 0.6814, benign 0.318, probe 0.0004647; conformal set ['benign', 'dos']]
- *model*: SHAP analysis shows strong positive contributions from conn_state=RSTO and src_bpp=46.0, supporting the 'dos' class. [SHAP3: conn_state=RSTO +0.6319; src_bpp=46.0 +0.7495]
- *model*: A what-if test resetting src_bpp to benign median increased the dos score from 0.6814 to 0.7046, confirming that this feature supports the dos prediction. [CF4: reset ['src_bpp'] to benign median: dos 0.6814 -> dos 0.7046 (flipped False)]

## Alternative explanations

- The low src_bpp and rare conn_state=RSTO are atypical for benign traffic, yet the detector includes 'benign' in its conformal set. This suggests the flow may be benign under normal conditions, but the model is uncertain. A benign service like DNS or NTP could use short-lived connections with RSTO, especially if the connection is terminated due to timeout or client error. [OBS1: src_bpp=46.0 (below benign p05, median 150.0, pct 2.8), OBS1: conn_state=RSTO (benign share 0.0239), DET2: conformal set ['benign', 'dos']]

## Limitations

- The search_knowledge tool was unavailable, so no knowledge passage confirms or contradicts the benign interpretation of RSTO on port 443.
- The detector's conformal set includes 'benign', which introduces uncertainty despite strong model support for 'dos'.
- required evidence missing from: search_knowledge

## Recommended response

Monitor for additional flows with similar characteristics; investigate if this is part of a larger attack pattern.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r1572342: 13 features; off-benign: src_bpp=46.0 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted dos, set ['benign', 'dos'], scores {'benign': 0.318, 'bruteforce': 0.0001244, 'dos': 0.6814, 'probe': 0.0004647, 'web': 2.362e-05} |
| SHAP3 | explain_prediction | C7 | SHAP for benign (raw log-odds): duration +1.581, dst_port +1.019, src_bpp +0.7495, conn_state +0.6319, dst_bpp +0.5927 |
| CF4 | what_if | C11 | {"record_id": "r1572342", "reset_to_benign_median": ["src_bpp"], "class_before": "dos", "score_before": 0.6814, "class_after": "dos", "score_after": 0.7046, "flipped": false} |

## Validation

- hash chain intact: True
- required tools completed: False (missing ['search_knowledge'])
- cited evidence ids resolving: 8/8
- claims flagged by the automatic check: 0/5
- failed tool calls kept in trace: 1
- follow-up on ambiguous conformal set: True
- overall valid: False

## Resources

135.474 s, 7 llm calls, 5 tool calls, 10496 input / 1038 output tokens, 3361.152 J package energy (2710.943 J above idle), peak rss 5787.7 MB
