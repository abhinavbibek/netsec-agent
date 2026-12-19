# Incident report: case21

- investigation: `case21-lean-20261218T235949` (lean config, diagnostic run)
- record: `r0610378`
- **decision: insufficient_evidence**
- severity: none | assessment confidence: low | human review: yes
- status: incomplete (stop: agent_done)

## Key findings

- *observed*: The flow shows typical DNS query behavior with short duration and normal packet counts. [OBS1: service=dns (benign share 0.216), duration=0.002241 (below benign p05, median 16.52, pct 4.6), src_pkts=1 (normal), dst_pkts=1 (normal)]
- *model*: The model cannot rule out bruteforce due to the conformal set including both benign and bruteforce. [DET2: conformal set ['benign', 'bruteforce']]
- *model*: SHAP analysis shows positive contributions from dns and src_bpp, which are consistent with normal DNS traffic but do not indicate an attack. [SHAP3: service=dns +1.478, src_bpp=80.0 +1.815]

## Alternative explanations

- The flow is a DNS query with very short duration and typical benign characteristics. The service=dns and conn_state=SF are common in normal operations. The SHAP contributions show positive values for dns and src_bpp, which are consistent with normal DNS traffic. The model's inclusion of 'bruteforce' in the conformal set suggests uncertainty, but the observed values do not indicate abnormal activity. This supports a benign interpretation. [OBS1: service=dns (benign share 0.216), conn_state=SF (benign share 0.844), duration=0.002241 (below benign p05, median 16.52, pct 4.6), DET2: conformal set ['benign', 'bruteforce'], SHAP3: service=dns +1.478, src_bpp=80.0 +1.815, src_bytes=52.0 +0.7424]
- The absence of HTTP errors or abnormal packet counts supports benign behavior. The model assigns moderate scores to all classes, with no clear dominance. The SHAP values for http_status_error and src_pkts are consistent with normal traffic. However, the presence of bruteforce in the conformal set indicates a model-level uncertainty, which may reflect a false positive or a legitimate attack that is not captured by current features. [DET2: predicted benign; scores benign 0.3188, dos 0.3054, bruteforce 0.2112, SHAP3: http_status_error=0 +0.601, src_pkts=1 +0.4497, src_ip_bytes=80 +0.3454]

## Limitations

- The search_knowledge tool is unavailable, so no knowledge passage supports or contradicts the interpretation of conn_state=SF or service=dns in this context.
- The model's prediction is not confident, and the conformal set includes bruteforce, which may indicate a false positive or an attack not captured by current features.
- No evidence confirms an attack, and the observed values are within normal ranges for DNS traffic.
- required evidence missing from: search_knowledge

## Recommended response

Human review is required to assess whether the flow represents a legitimate attack or a benign service interaction, especially given the model's uncertainty and the absence of clear attack indicators.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r0610378: 13 features; off-benign: duration=0.002241 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted benign, set ['benign', 'bruteforce'], scores {'benign': 0.3188, 'bruteforce': 0.2112, 'dos': 0.3054, 'probe': 0.08848, 'web': 0.07609} |
| SHAP3 | explain_prediction | C7 | SHAP for bruteforce (raw log-odds): src_bpp +1.815, service +1.478, src_bytes +0.7424, http_status_error +0.601, src_pkts +0.4497 |

## Validation

- hash chain intact: True
- required tools completed: False (missing ['search_knowledge'])
- cited evidence ids resolving: 8/8
- claims flagged by the automatic check: 0/5
- failed tool calls kept in trace: 1
- follow-up on ambiguous conformal set: True
- overall valid: False

## Resources

150.549 s, 6 llm calls, 4 tool calls, 8836 input / 1194 output tokens, 3734.384 J package energy (3011.827 J above idle), peak rss 7428.6 MB
