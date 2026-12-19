# Incident report: case24

- investigation: `case24-lean-20261219T000920` (lean config, diagnostic run)
- record: `r1408596`
- **decision: insufficient_evidence**
- severity: none | assessment confidence: low | human review: yes
- status: incomplete (stop: agent_done)

## Key findings

- *observed*: The flow record shows normal DNS traffic behavior. [OBS1: service=dns (benign share 0.216), conn_state=SF (benign share 0.844), dst_port=53 (benign share 0.207)]
- *model*: The model predicts 'dos' with a score of 0.41, but includes 'benign' in its conformal set. [DET2: predicted dos; scores dos 0.41, benign 0.3758, web 0.1125; conformal set ['benign', 'bruteforce', 'dos']]
- *model*: SHAP contributions show strong support for benign features, such as service=dns and dst_port=53. [SHAP3: service=dns +1.139; dst_port=53 +0.5354; http_status_error=0 +0.5491]

## Alternative explanations

- The observed values match typical benign DNS traffic. A DNS query with established connection state (SF) and standard port 53 is common and expected in normal network operations. The SHAP contributions confirm that these features strongly support the benign classification. [OBS1: service=dns, conn_state=SF, dst_port=53, SHAP3: service=dns +1.139, dst_port=53 +0.5354, http_status_error=0 +0.5491]

## Limitations

- The detector's conformal set includes 'benign', meaning it cannot rule out benign activity.
- The search_knowledge tool is unavailable, so no knowledge passage confirms or contradicts the benign interpretation of conn_state=SF and service=dns.
- No evidence supports a probe, brute-force, or web attack; all attack-related features are absent or normal.
- required evidence missing from: search_knowledge

## Recommended response

No action required. This flow is consistent with normal DNS traffic and does not exhibit signs of an attack. The model's prediction of 'dos' is not supported by the observed features or the SHAP explanation.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r1408596: 13 features; off-benign: none |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted dos, set ['benign', 'bruteforce', 'dos'], scores {'benign': 0.3758, 'bruteforce': 0.06328, 'dos': 0.41, 'probe': 0.03845, 'web': 0.1125} |
| SHAP3 | explain_prediction | C7 | SHAP for benign (raw log-odds): service +1.139, byte_ratio +0.8532, http_status_error +0.5491, dst_port +0.5354, dst_bpp +0.4518 |

## Validation

- hash chain intact: True
- required tools completed: False (missing ['search_knowledge'])
- cited evidence ids resolving: 5/5
- claims flagged by the automatic check: 0/4
- failed tool calls kept in trace: 2
- follow-up on ambiguous conformal set: True
- overall valid: False

## Resources

117.009 s, 7 llm calls, 5 tool calls, 10401 input / 960 output tokens, 2903.088 J package energy (2341.502 J above idle), peak rss 8583.2 MB
