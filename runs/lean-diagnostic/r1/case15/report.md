# Incident report: case15

- investigation: `case15-lean-20261218T234449` (lean config, diagnostic run)
- record: `r0705627`
- **decision: insufficient_evidence**
- severity: none | assessment confidence: low | human review: yes
- status: incomplete (stop: agent_done)

## Key findings

- *observed*: The flow shows an HTTP status error (http_status_error=1) that is above the benign p95 (median 0.0, pct 100.0), indicating an error response from the HTTP service. [OBS1]
- *model*: The model predicts 'web' with a score of 1.0 and assigns negligible scores to benign (2.757e-07) and dos (1.585e-07), indicating strong model confidence in a web-based classification. [DET2]
- *model*: SHAP analysis shows that http_status_error=1 contributes +5.011 (raw log-odds), files_total_bytes=459.0 contributes +2.137, and src_bpp=77.0 contributes +1.147, all of which support the 'web' prediction. [SHAP3]
- *knowledge*: The observed error response and traffic metrics are consistent with a web service behavior, but without knowledge of whether such errors are typical in benign or malicious traffic, the interpretation remains ambiguous. [OBS1, SHAP3]

## Alternative explanations

- An HTTP status error (e.g., 404, 500) may result from a legitimate service error or a benign request failure, such as a missing resource or temporary server issue. This does not necessarily indicate an attack. [OBS1: http_status_error=1 (above benign p95, median 0.0, pct 100.0)]
- The model classifies the flow as 'web' with high confidence, but this is based on features like http_status_error=1 and file transfer size. Without knowledge of whether such errors are common in benign or malicious traffic, the classification cannot be validated. [DET2: predicted web; scores web 1.0, benign 2.757e-07, dos 1.585e-07]

## Limitations

- The search_knowledge tool failed to return any results for queries about Zeek conn_state=SF or http_status_error=1, preventing validation of whether this error is indicative of an attack or a benign service behavior.
- The model's prediction of 'web' is not confirmed by real-world attack mechanisms or benign service behaviors due to missing knowledge about the significance of HTTP status errors in traffic patterns.
- required evidence missing from: search_knowledge

## Recommended response

Human review is required to determine whether the HTTP status error is part of a legitimate service failure or an attack vector, especially given the absence of supporting knowledge about the behavior of such errors in benign or malicious flows.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r0705627: 13 features; off-benign: http_status_error=1 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted web, set ['web'], scores {'benign': 2.757e-07, 'bruteforce': 4.052e-09, 'dos': 1.585e-07, 'probe': 7.922e-09, 'web': 1.0} |
| SHAP3 | explain_prediction | C7 | SHAP for web (raw log-odds): http_status_error +5.011, files_total_bytes +2.137, src_bpp +1.147, byte_ratio +0.94, duration +0.8098 |

## Validation

- hash chain intact: True
- required tools completed: False (missing ['search_knowledge'])
- cited evidence ids resolving: 7/7
- claims flagged by the automatic check: 2/6
- failed tool calls kept in trace: 2
- follow-up on ambiguous conformal set: not needed
- overall valid: False

## Resources

147.664 s, 7 llm calls, 5 tool calls, 10737 input / 1121 output tokens, 3662.874 J package energy (2954.16 J above idle), peak rss 5478.0 MB
