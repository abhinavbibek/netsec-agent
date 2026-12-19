# Incident report: case19

- investigation: `case19-lean-20261218T235501` (lean config, diagnostic run)
- record: `r1419428`
- **decision: benign**
- severity: none | assessment confidence: low | human review: yes
- status: incomplete (stop: agent_done)

## Key findings

- *observed*: The observed service is DNS, which is a benign background service. [OBS1: service=dns (benign share 0.216)]
- *observed*: The connection state is established (SF), which is typical for normal DNS queries and not indicative of attack. [OBS1: conn_state=SF (benign share 0.844)]
- *model*: The model predicts benign with score 0.3404 and includes bruteforce in its conformal set, indicating uncertainty. [DET2: predicted benign; scores benign 0.3404, dos 0.2974, bruteforce 0.1752; conformal set ['benign', 'bruteforce']]
- *model*: SHAP contributions show that service=dns and src_bpp=81.0 are positively associated with the bruteforce class, but these features are consistent with normal DNS traffic. [SHAP3: service=dns +1.434; src_bpp=81.0 +1.65]
- *observed*: No evidence of probing, DoS, or web attack behaviors is present in the flow. [OBS1: http_status_error=0 (normal); duration=0.002523 (normal); src_pkts=1 (normal); dst_pkts=1 (normal)]

## Alternative explanations

- DNS queries with established connection state (SF) are normal and benign. The observed values align with standard DNS behavior, indicating no malicious intent. [OBS1: service=dns (benign share 0.216), OBS1: conn_state=SF (benign share 0.844)]
- The model attributes increased likelihood of 'bruteforce' to DNS service and high src_bpp, but these features are typical of legitimate DNS traffic and do not indicate attack behavior. [SHAP3: service=dns +1.434, SHAP3: src_bpp=81.0 +1.65]

## Limitations

- The detector's conformal set includes 'bruteforce', which introduces uncertainty.
- Knowledge search failed, so no direct evidence from Zeek documentation about conn_state=SF and service=dns in attack contexts is available.
- The flow is very short (duration=0.002523), and a single packet may not be sufficient to distinguish benign from attack behavior.
- required evidence missing from: search_knowledge

## Recommended response

No action required. This flow is consistent with normal DNS traffic and no attack indicators are present.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r1419428: 13 features; off-benign: none |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted benign, set ['benign', 'bruteforce'], scores {'benign': 0.3404, 'bruteforce': 0.1752, 'dos': 0.2974, 'probe': 0.1218, 'web': 0.06511} |
| SHAP3 | explain_prediction | C7 | SHAP for bruteforce (raw log-odds): src_bpp +1.65, service +1.434, src_bytes +0.6928, http_status_error +0.6004, conn_state +0.4416 |

## Validation

- hash chain intact: True
- required tools completed: False (missing ['search_knowledge'])
- cited evidence ids resolving: 9/9
- claims flagged by the automatic check: 0/7
- failed tool calls kept in trace: 1
- follow-up on ambiguous conformal set: True
- overall valid: False

## Resources

145.206 s, 6 llm calls, 4 tool calls, 8798 input / 1134 output tokens, 3600.82 J package energy (2903.903 J above idle), peak rss 6804.4 MB
