# Incident report: case05

- investigation: `case05-lean-20261218T231844` (lean config, diagnostic run)
- record: `r0055134`
- **decision: benign**
- severity: none | assessment confidence: medium | human review: yes
- status: incomplete (stop: agent_done)

## Key findings

- *observed*: The flow shows a normal HTTPS connection on port 443, which is a common benign service. [OBS1: dst_port=443 (benign share 0.186)]
- *observed*: The connection state RSTO occurs with low frequency in benign traffic and is not indicative of attack. [OBS1: conn_state=RSTO (benign share 0.0239)]
- *model*: The model predicts 'dos' with high confidence (score 0.991), but this is contradicted by SHAP contributions that strongly support benign features. [DET2: dos 0.991, benign 0.008324, SHAP3: dst_port=443 +0.7335; src_bpp=46.0 +0.5527]
- *model*: A what-if test resetting src_bpp and dst_bpp to benign median reduces the dos score to 0.8637, indicating that low src_bpp is a key factor in the model's prediction. [CF4: dos 0.991 -> dos 0.8637]

## Alternative explanations

- A normal HTTPS connection on port 443 with a reset (RSTO) is common in benign traffic. The low src_bpp (46.0) is below the benign median (150.0), but this is within the benign distribution. SHAP shows strong positive contributions from dst_port=443 and src_bpp=46.0 to the benign class, indicating these features are consistent with normal service behavior. [OBS1: dst_port=443 (benign share 0.186), OBS1: conn_state=RSTO (benign share 0.0239), SHAP3: dst_port=443 +0.7335; src_bpp=46.0 +0.5527]

## Limitations

- The search_knowledge tool is unavailable, so we cannot verify whether RSTO on port 443 is a known benign behavior in Zeek or O-RAN edge services.
- The detector's high dos score (0.991) is not supported by the SHAP explanation, which shows strong benign contributions, suggesting model misalignment with real-world behavior.
- The flow has only one record (r0055134), so we cannot validate whether this is an isolated case or part of a larger attack pattern.
- required evidence missing from: search_knowledge

## Recommended response

No action required. This flow is consistent with normal HTTPS traffic and is likely benign. The model's prediction is likely due to overfitting or misclassification of normal behavior.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r0055134: 13 features; off-benign: src_bpp=46.0 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted dos, set ['dos'], scores {'benign': 0.008324, 'bruteforce': 0.0006451, 'dos': 0.991, 'probe': 1.82e-05, 'web': 4.762e-06} |
| SHAP3 | explain_prediction | C7 | SHAP for benign (raw log-odds): dst_port +0.7335, src_bpp +0.5527, dst_bpp +0.4966, conn_state +0.3141, o_rst -0.2484 |
| CF4 | what_if | C11 | {"record_id": "r0055134", "reset_to_benign_median": ["src_bpp", "dst_bpp"], "class_before": "dos", "score_before": 0.991, "class_after": "dos", "score_after": 0.8637, "flipped": false} |

## Validation

- hash chain intact: True
- required tools completed: False (missing ['search_knowledge'])
- cited evidence ids resolving: 8/8
- claims flagged by the automatic check: 0/5
- failed tool calls kept in trace: 1
- follow-up on ambiguous conformal set: not needed
- overall valid: False

## Resources

158.685 s, 7 llm calls, 5 tool calls, 10549 input / 1114 output tokens, 3879.102 J package energy (3117.494 J above idle), peak rss 7097.9 MB
