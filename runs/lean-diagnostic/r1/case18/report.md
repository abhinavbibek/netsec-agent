# Incident report: case18

- investigation: `case18-lean-20261218T235140` (lean config, diagnostic run)
- record: `r1561140`
- **decision: insufficient_evidence**
- severity: none | assessment confidence: low | human review: yes
- status: incomplete (stop: agent_done)

## Key findings

- *observed*: The observed flow is a DNS query with established connection (conn_state=SF), which is a standard benign service behavior. [OBS1: service=dns (benign share 0.216), OBS1: conn_state=SF (benign share 0.844)]
- *model*: The model's prediction includes both benign and bruteforce, indicating uncertainty. [DET2: predicted bruteforce; scores bruteforce 0.3543, benign 0.2678; conformal set ['benign', 'bruteforce']]
- *model*: The SHAP explanation for benign shows strong support from DNS-specific features, such as service=dns, dst_port=53, and dst_bpp=268.0. [SHAP4: service=dns +1.216, SHAP4: dst_port=53 +0.5192, SHAP4: dst_bpp=268.0 +0.5018]
- *model*: The SHAP explanation for bruteforce includes service=dns and src_bpp=68.0, but these features are typical of normal DNS traffic and not indicative of brute-force attempts. [SHAP3: service=dns +1.459, SHAP3: src_bpp=68.0 +1.373]
- *observed*: No evidence of anomalous behavior (e.g., high packet rate, repeated errors, or large data volume) supports an attack. [OBS1: src_pkts=1, dst_pkts=1, duration=0.002703, src_bytes=40.0, dst_bytes=240.0]

## Alternative explanations

- The observed flow is a standard DNS query with established connection (conn_state=SF), which is a common and benign service behavior. The SHAP contribution for benign is strong and centered on DNS-specific features, indicating that the flow fits expected normal patterns. [OBS1: service=dns (benign share 0.216), OBS1: conn_state=SF (benign share 0.844), SHAP4: service=dns +1.216, SHAP4: dst_port=53 +0.5192, SHAP4: dst_bpp=268.0 +0.5018]

## Limitations

- The detector's conformal set includes both benign and bruteforce, meaning the model cannot rule out benign activity.
- The SHAP contributions for bruteforce are driven by features (e.g., service=dns, src_bpp) that are common in normal DNS traffic, not indicative of attack behavior.
- No knowledge passage was retrieved due to search_knowledge unavailability, limiting interpretation of conn_state=SF in DNS context.
- required evidence missing from: search_knowledge

## Recommended response

No action required; the flow is consistent with normal DNS traffic and no attack indicators are present.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r1561140: 13 features; off-benign: none |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted bruteforce, set ['benign', 'bruteforce'], scores {'benign': 0.2678, 'bruteforce': 0.3543, 'dos': 0.2858, 'probe': 0.07838, 'web': 0.01375} |
| SHAP3 | explain_prediction | C7 | SHAP for bruteforce (raw log-odds): service +1.459, src_bpp +1.373, src_bytes +0.6533, http_status_error +0.5773, src_pkts +0.4451 |
| SHAP4 | explain_prediction | C13 | SHAP for benign (raw log-odds): service +1.216, byte_ratio +0.6277, http_status_error +0.5308, dst_port +0.5192, dst_bpp +0.5018 |

## Validation

- hash chain intact: True
- required tools completed: False (missing ['search_knowledge'])
- cited evidence ids resolving: 14/14
- claims flagged by the automatic check: 0/6
- failed tool calls kept in trace: 1
- follow-up on ambiguous conformal set: True
- overall valid: False

## Resources

199.393 s, 8 llm calls, 5 tool calls, 13318 input / 1417 output tokens, 4941.415 J package energy (3984.43 J above idle), peak rss 6472.4 MB
