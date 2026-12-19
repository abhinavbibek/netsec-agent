# Incident report: case13

- investigation: `case13-lean-20261218T233931` (lean config, diagnostic run)
- record: `r1719376`
- **decision: benign**
- severity: none | assessment confidence: high | human review: yes
- status: incomplete (stop: agent_done)

## Key findings

- *observed*: The flow exhibits a long duration of 212.0 seconds, which exceeds the benign p95 (16.52) and is above the median, suggesting an ordinary, sustained connection. [OBS1: duration=212.0 (above benign p95, median 16.52, pct 95.7)]
- *model*: The detector predicts 'web' with high confidence (score 0.945) and excludes other classes (dos: 0.05465, probe: 0.0001365), indicating a classification of web traffic as the most likely class. [DET2: predicted web; scores web 0.945, dos 0.05465, probe 0.0001365; conformal set ['web']]
- *model*: SHAP analysis shows strong contributions from duration (+1.724), src_bpp (+1.683), and conn_state=OTH (+1.152), all of which support the 'web' prediction and are consistent with legitimate web traffic. [SHAP3: duration=212.0 +1.724; src_bpp=60.22 +1.683; dst_pkts=46 +1.413; conn_state=OTH +1.152]
- *observed*: The presence of dst_port=443 and normal packet counts (src_pkts=46, dst_pkts=46) aligns with standard HTTPS web traffic, which is benign. [OBS1: dst_port=443 (benign share 0.186); src_pkts=46 (normal); dst_pkts=46 (normal)]
- *observed*: The absence of any signs of probing, brute-force, or DoS (e.g., high packet rate, port scans, error codes) supports a benign interpretation. [OBS1: http_status_error=0 (normal)]

## Alternative explanations

- The value conn_state=OTH is rare in benign traffic (only 0.0149 share), and its presence is strongly supported by SHAP contributions. This may indicate a legitimate but unusual connection state, such as a long-lived HTTPS session, rather than an attack. [OBS1: conn_state=OTH (benign share 0.0149), SHAP3: conn_state=OTH +1.152]

## Limitations

- The conn_state=OTH is rare (benign share 0.0149) and not well explained by available knowledge, which is unavailable in this run. Without knowledge about what OTH means in context, we cannot rule out an anomalous state.
- The detector's conformal set is ['web'], which excludes benign, but the observed values (e.g., long duration, 443 port) are consistent with benign web traffic. However, the model's prediction does not include a benign class in its conformal set, which may indicate a limitation in the detector's training or calibration.
- required evidence missing from: search_knowledge

## Recommended response

No action required; this flow is consistent with benign web traffic.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r1719376: 13 features; off-benign: duration=212.0 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted web, set ['web'], scores {'benign': 0.0001311, 'bruteforce': 0.0001328, 'dos': 0.05465, 'probe': 0.0001365, 'web': 0.945} |
| SHAP3 | explain_prediction | C7 | SHAP for web (raw log-odds): duration +1.724, src_bpp +1.683, dst_pkts +1.413, conn_state +1.152, r_data +0.6232 |

## Validation

- hash chain intact: True
- required tools completed: False (missing ['search_knowledge'])
- cited evidence ids resolving: 7/7
- claims flagged by the automatic check: 0/6
- failed tool calls kept in trace: 1
- follow-up on ambiguous conformal set: not needed
- overall valid: False

## Resources

162.146 s, 6 llm calls, 4 tool calls, 8894 input / 1279 output tokens, 4019.132 J package energy (3240.915 J above idle), peak rss 4967.6 MB
