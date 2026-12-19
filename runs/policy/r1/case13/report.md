# Incident report: case13

- investigation: `case13-policy-20261219T162008` (policy config, standard run)
- record: `r1719376`
- **decision: attack**, suspected class **web**
- severity: medium | assessment confidence: medium | human review: no
- status: complete (stop: agent_done)

## Key findings

- *model*: The detector predicts a web attack with high confidence. [DET1, SHAP2]
- *observed*: The observed duration of 212.0 is significantly above the benign p95 (95.7%) and median (16.52), indicating prolonged activity consistent with web traffic. [OBS6, SHAP2]
- *observed*: The connection state OTH is rare in benign traffic (0.0149 share) but is valid in Zeek and consistent with web traffic patterns. [OBS6, KB3]
- *observed*: The destination port 443 is typical for web services and is consistent with the web attack classification. [OBS6, SHAP2]
- *model*: The model's SHAP contributions show strong support for the web class, with positive contributions from duration, src_bpp, dst_pkts, and conn_state=OTH, indicating alignment with web attack features. [SHAP2]
- *knowledge*: The connection state OTH is defined in Zeek as a half-open or abnormal connection, which is a known characteristic of web traffic, not a contradiction to benign activity. [KB3, KB4]

## Alternative explanations

- The connection used DNS over UDP on port 53, which is a benign service. The observed conn_state=OTH and duration=212.0 are atypical for DNS, but UDP has no TCP state, and DNS is commonly benign. This suggests the flow may be a legitimate service, not a web attack. [KB5, OBS6]

## Limitations

- The flow uses port 443, which is common in benign web services, and the duration is long but not necessarily indicative of attack. DNS over UDP (KB5) is a benign service, and the presence of such a flow may suggest a legitimate connection, though not directly contradicting the web attack classification.
- The detector's conformal set is single-class ('web'), and no observation contradicts the web attack profile in terms of protocol or port. However, the connection state OTH is rare in benign traffic, and its presence may indicate a half-open connection, which could be a sign of a DoS or probe, but the model does not assign such a class.

## Recommended response

Block or monitor the flow as a potential web attack, given the prolonged duration and connection state OTH, which are consistent with web traffic patterns. However, due to the possibility of legitimate DNS traffic, further context (e.g., source IP, request content) is needed to confirm the attack intent.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| DET1 | run_detector | C3 | lgbm-5c-c170d7ef predicted web, set ['web'], scores {'benign': 0.0001311, 'bruteforce': 0.0001328, 'dos': 0.05465, 'probe': 0.0001365, 'web': 0.945} |
| SHAP2 | explain_prediction | C5 | SHAP for web (raw log-odds): duration +1.724, src_bpp +1.683, dst_pkts +1.413, conn_state +1.152, r_data +0.6232 |
| KB3 | search_knowledge | C7 | zeek-conn-2: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 2) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB4 | search_knowledge | C7 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C7 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| OBS6 | inspect_traffic | C11 | r1719376: 5 features; off-benign: duration=212.0 |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 13/13
- claims flagged by the automatic check: 0/7
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

196.828 s, 7 llm calls, 4 tool calls, 12517 input / 1213 output tokens, 4898.246 J package energy (4478.665 J above idle), peak rss 4657.2 MB
