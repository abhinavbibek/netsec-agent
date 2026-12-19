# Incident report: case14

- investigation: `case14-lean-20261218T234215` (lean config, diagnostic run)
- record: `r0904749`
- **decision: insufficient_evidence**
- severity: none | assessment confidence: low | human review: yes
- status: incomplete (stop: agent_done)

## Key findings

- *observed*: The flow shows an HTTP status error, which is above the benign p95 (median 0.0, pct 100.0). [OBS1]
- *model*: The model predicts 'web' with high confidence (score 1.0) and a conformal set of ['web'], with no benign or DOS class in the set. [DET2]
- *model*: SHAP analysis shows strong contributions from http_status_error=1 (+5.136), files_total_bytes=274.0 (+2.265), and conn_state=SF (+0.4737), indicating these features are key to the model's prediction of 'web'. [SHAP3]
- *knowledge*: The presence of conn_state=SF and http_status_error=1 in a benign context is not confirmed by available knowledge, as search_knowledge is unavailable. [OBS1, SHAP3]

## Alternative explanations

- An HTTP status error (e.g., 404 or 500) is common in normal web traffic and may result from legitimate client-server interactions, such as a missing resource or server error, not necessarily indicating an attack. [OBS1: http_status_error=1 (above benign p95, median 0.0, pct 100.0)]
- conn_state=SF (Syn-Fin) indicates a completed TCP connection, which is typical for benign web traffic and not indicative of an attack. [OBS1: conn_state=SF (benign share 0.844), SHAP3: conn_state=SF +0.4737]

## Limitations

- The model's prediction of 'web' is not validated by knowledge of what benign web traffic looks like under these conditions.
- search_knowledge is unavailable, preventing verification of whether http_status_error=1 or conn_state=SF are typical in benign services.
- The flow has no other indicators (e.g., high packet rate, repeated connections, port scanning) that would support an attack beyond the HTTP error.
- required evidence missing from: search_knowledge

## Recommended response

Human review is required to determine whether the HTTP status error and connection state are part of normal service behavior or indicate an attack.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r0904749: 13 features; off-benign: http_status_error=1 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted web, set ['web'], scores {'benign': 2.309e-05, 'bruteforce': 2.408e-07, 'dos': 3.378e-06, 'probe': 5.592e-08, 'web': 1.0} |
| SHAP3 | explain_prediction | C9 | SHAP for web (raw log-odds): http_status_error +5.136, files_total_bytes +2.265, src_bpp +0.7539, duration +0.565, conn_state +0.4737 |

## Validation

- hash chain intact: True
- required tools completed: False (missing ['search_knowledge'])
- cited evidence ids resolving: 8/8
- claims flagged by the automatic check: 2/6
- failed tool calls kept in trace: 3
- follow-up on ambiguous conformal set: not needed
- overall valid: False

## Resources

152.278 s, 8 llm calls, 6 tool calls, 12700 input / 1107 output tokens, 3774.685 J package energy (3043.826 J above idle), peak rss 5328.1 MB
