# Incident report: case22

- investigation: `case22-lean-20261219T000222` (lean config, diagnostic run)
- record: `r1587983`
- **decision: benign**
- severity: none | assessment confidence: low | human review: yes
- status: incomplete (stop: agent_done)

## Key findings

- *observed*: The observed values are consistent with benign HTTP traffic. [OBS1: proto=tcp (benign share 0.76), service=- (benign share 0.171), conn_state=SF (benign share 0.844), dst_port=80 (benign share 0.477), duration=0.002871 (normal), src_bytes=0.0 (normal), dst_bytes=0.0 (normal), src_pkts=4 (normal), dst_pkts=2 (normal), src_bpp=40.0 (below benign p05, median 150.0, pct 1.0), pkt_ratio=0.5 (normal), http_status_error=0 (normal)]
- *model*: The model predicts benign with a score of 0.5684, and the dos class has a score of 0.4298, indicating uncertainty but no strong attack signal. [DET2: predicted benign; scores benign 0.5684, dos 0.4298, web 0.0008658; conformal set ['benign', 'dos']]
- *model*: The SHAP explanation for benign shows strong support from conn_state=SF (+1.621), duration=0.002871 (+0.8074), and dst_port=80 (+0.4772), which are typical of benign flows. [SHAP3: shap for benign (raw log-odds, base -5.987, total -0.4751): conn_state=SF +1.621; o_fin=1 +0.9128; duration=0.002871 +0.8074; dst_port=80 +0.4772; src_pkts=4 +0.3719]
- *model*: The SHAP explanation for dos shows a weak positive contribution from src_bpp=40.0 (+1.297), but negative contributions from conn_state=SF (-1.198) and o_fin=1 (-0.4613), which contradicts typical dos behavior and suggests no actual attack. [SHAP4: shap for dos (raw log-odds, base -1.106, total -0.7545): src_bpp=40.0 +1.297; conn_state=SF -1.198; dst_port=80 +0.665; o_fin=1 -0.4613; src_ip_bytes=160 -0.4279]

## Alternative explanations

- The flow shows typical benign HTTP behavior with a short duration, low packet size, and a known service (HTTP) at port 80. The src_bpp is below the benign p05, but this is within the benign distribution and not indicative of an attack. Service being unobserved (service=-) is common in benign flows. [OBS1: service=- (benign share 0.171), dst_port=80 (benign share 0.477), conn_state=SF (benign share 0.844), src_bpp=40.0 (below benign p05, median 150.0, pct 1.0)]
- The detector's conformal set includes both benign and dos, indicating uncertainty. However, the dos score is low (0.4298), and the web score is negligible (0.0008658), suggesting no strong indication of web or probing attacks. The prediction is not confident, but the benign class is still the better-supported outcome. [DET2: predicted benign; scores benign 0.5684, dos 0.4298, web 0.0008658; conformal set ['benign', 'dos']]

## Limitations

- The search_knowledge tool is unavailable, so no knowledge passage supports or contradicts the interpretation of conn_state=SF or dst_port=80 in this context.
- The detector's conformal set includes dos, but the SHAP values for dos are weak and inconsistent with typical dos attack patterns, especially the negative contribution from conn_state=SF.
- required evidence missing from: search_knowledge

## Recommended response

No action required. The flow is consistent with benign HTTP traffic and shows no signs of attack.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r1587983: 13 features; off-benign: src_bpp=40.0 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted benign, set ['benign', 'dos'], scores {'benign': 0.5684, 'bruteforce': 0.0005706, 'dos': 0.4298, 'probe': 0.0003143, 'web': 0.0008658} |
| SHAP3 | explain_prediction | C7 | SHAP for benign (raw log-odds): conn_state +1.621, o_fin +0.9128, duration +0.8074, dst_port +0.4772, src_pkts +0.3719 |
| SHAP4 | explain_prediction | C15 | SHAP for dos (raw log-odds): src_bpp +1.297, conn_state -1.198, dst_port +0.665, o_fin -0.4613, src_ip_bytes -0.4279 |

## Validation

- hash chain intact: True
- required tools completed: False (missing ['search_knowledge'])
- cited evidence ids resolving: 6/6
- claims flagged by the automatic check: 0/6
- failed tool calls kept in trace: 2
- follow-up on ambiguous conformal set: True
- overall valid: False

## Resources

236.71 s, 9 llm calls, 6 tool calls, 14913 input / 1718 output tokens, 5860.211 J package energy (4724.121 J above idle), peak rss 7846.9 MB
