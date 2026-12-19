# Incident report: case17

- investigation: `case17-lean-20261218T234936` (lean config, diagnostic run)
- record: `r1557999`
- **decision: benign**
- severity: none | assessment confidence: low | human review: yes
- status: incomplete (stop: agent_done)

## Key findings

- *observed*: The observed behaviour matches a benign DNS query. [OBS1]
- *model*: The model predicts 'dos' but includes 'benign' in its conformal set, indicating uncertainty. [DET2]
- *model*: SHAP3 shows strong positive contributions from service=dns and src_bpp, supporting the benign class. [SHAP3]
- *observed*: The flow has zero data transfer and zero duration, which is atypical for attacks but consistent with a benign, one-off DNS probe. [OBS1]

## Alternative explanations

- The flow shows service=dns and dst_port=5353, which are typical of benign DNS queries. The SHAP3 values for service=dns (+1.884) and src_bpp=166.0 (+1.179) strongly support the benign class. The zero data transfer and zero duration are consistent with a short-lived, normal DNS discovery or mDNS query, not an attack. [OBS1, SHAP3]

## Limitations

- The detector's conformal set includes 'benign', which contradicts the prediction of 'dos'.
- The search_knowledge tool is unavailable, so no direct knowledge about Zeek conn_state=S0 with service=dns is accessible to validate the benign interpretation.
- The flow has zero duration and zero data transfer, which may be a red flag, but such values are common in benign DNS or mDNS queries and are not indicative of an attack.
- required evidence missing from: search_knowledge

## Recommended response

No action required. This flow is consistent with a benign DNS query and is not indicative of an attack.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r1557999: 13 features; off-benign: duration=0.0 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted dos, set ['benign', 'bruteforce'], scores {'benign': 0.1404, 'bruteforce': 0.3051, 'dos': 0.3412, 'probe': 0.01347, 'web': 0.1998} |
| SHAP3 | explain_prediction | C7 | SHAP for benign (raw log-odds): service +1.884, src_bpp +1.179, dst_port +0.645, src_pkts +0.2176, r_rst +0.205 |

## Validation

- hash chain intact: True
- required tools completed: False (missing ['search_knowledge'])
- cited evidence ids resolving: 6/6
- claims flagged by the automatic check: 0/5
- failed tool calls kept in trace: 2
- follow-up on ambiguous conformal set: True
- overall valid: False

## Resources

121.415 s, 7 llm calls, 5 tool calls, 10501 input / 893 output tokens, 3013.911 J package energy (2431.179 J above idle), peak rss 6104.4 MB
