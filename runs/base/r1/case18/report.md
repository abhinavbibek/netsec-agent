# Incident report: case18

- investigation: `case18-base-20261218T220706` (base config, standard run)
- record: `r1561140`
- **decision: insufficient_evidence**
- severity: none | assessment confidence: low | human review: yes
- status: complete (stop: agent_done)

## Key findings

- *observed*: The flow exhibits typical benign DNS behavior with service DNS, dst_port 53, and conn_state SF. [OBS1, KB4, KB5]
- *model*: The model assigns 0.2678 to benign and 0.3543 to bruteforce, with both classes in the conformal set. [DET2]
- *model*: SHAP analysis shows that DNS service, src_bpp, and src_bytes support the bruteforce prediction, while DNS service, byte_ratio, and dst_port support the benign prediction. [SHAP3, SHAP7]
- *observed*: The observed values are within benign percentiles for duration, src_bytes, dst_bytes, src_pkts, dst_pkts, and src_bpp, indicating no deviation from typical benign traffic. [OBS1]
- *knowledge*: KB4 and KB5 confirm that SF conn_state in DNS traffic indicates normal establishment and termination, consistent with benign operations. [KB4, KB5]

## Alternative explanations

- The observed values—DNS service, UDP port 53, conn_state SF, and short duration—are typical of benign DNS traffic. SHAP contributions show that DNS service, byte_ratio, and http_status_error support both benign and bruteforce classes, indicating no unique attack signature. KB4 and KB5 confirm that SF conn_state in DNS traffic denotes normal establishment and termination, consistent with benign behavior. This suggests the flow is a legitimate DNS query, not an attack. [OBS1, SHAP3, SHAP7, KB4, KB5]

## Limitations

- The detector's conformal set includes both benign and bruteforce, indicating uncertainty.
- SHAP contributions are shared between classes, with no feature uniquely supporting an attack.
- Background services like DNS are common in benign traffic and may be misclassified without deeper context.
- No evidence of attack-specific indicators such as repeated requests, high packet rates, or error codes is present.

## Recommended response

The flow appears to be a legitimate DNS query. Due to the model's ambiguity and alignment with known benign DNS behavior, no attack is confirmed. Further analysis of multiple flows or additional features (e.g., request patterns, source IP reputation) is needed to rule out potential brute-force attempts.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r1561140: 13 features; off-benign: none |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted bruteforce, set ['benign', 'bruteforce'], scores {'benign': 0.2678, 'bruteforce': 0.3543, 'dos': 0.2858, 'probe': 0.07838, 'web': 0.01375} |
| SHAP3 | explain_prediction | C7 | SHAP for bruteforce (raw log-odds): service +1.459, src_bpp +1.373, src_bytes +0.6533, http_status_error +0.5773, src_pkts +0.4451 |
| KB4 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB5 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB6 | search_knowledge | C9 | rfc6762-1: RFC 6762: Multicast DNS (Sections 2 and 3) (IETF RFC Editor) <https://www.rfc-editor.org/rfc/rfc6762> |
| SHAP7 | explain_prediction | C13 | SHAP for benign (raw log-odds): service +1.216, byte_ratio +0.6277, http_status_error +0.5308, dst_port +0.5192, dst_bpp +0.5018 |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 14/14
- claims flagged by the automatic check: 0/6
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: True
- overall valid: True

## Resources

335.239 s, 8 llm calls, 5 tool calls, 22590 input / 1125 output tokens, 8294.713 J package energy (7254.554 J above idle), peak rss 11288.0 MB
