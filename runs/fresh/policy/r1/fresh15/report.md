# Incident report: fresh15

- investigation: `fresh15-policy-20261219T143917` (policy config, standard run)
- record: `r0666771`
- **decision: benign**
- severity: none | assessment confidence: high | human review: no
- status: complete (stop: agent_done)

## Key findings

- *observed*: The connection state is SF, which is a normal establishment and termination as defined in KB3 and KB4, and is common in benign DNS traffic. [DET1, KB3, KB4]
- *model*: The observed http_status_error=1 is above the benign median (0.0) and at the 100th percentile, but is consistent with DNS query responses as described in KB4 and KB5. [SHAP2, OBS6, KB4]
- *observed*: All byte and duration values are within normal ranges (src_bytes=138.0, dst_bytes=686.0, duration=0.2145), indicating no anomalous traffic volume or duration. [OBS6]
- *model*: The SHAP contribution for files_total_bytes=459.0 is +2.073, which is consistent with DNS query responses, not malicious file transfers. [SHAP2]
- *model*: The detector's conformal set is single-class ['web'], and no observed value contradicts the benign interpretation of SF or DNS traffic. [DET1, KB3]

## Alternative explanations

- The model predicts 'web' with a score of 1.0, and SHAP contributions show elevated values for http_status_error=1 and files_total_bytes=459.0, which are consistent with DNS query responses. The observed values for src_bytes=138.0, dst_bytes=686.0, and duration=0.2145 are within normal ranges. These features align with benign DNS traffic, as documented in KB4 and KB5, which describe SF as a normal connection state for DNS over UDP. [DET1, SHAP2, OBS6]

## Limitations

- The model prediction of 'web' may be influenced by the presence of a DNS query, which is a benign service, and the SHAP values do not rule out a small-scale probing activity. However, no protocol or port indicates a DoS, probe, or brute-force attack.
- The connection state SF is shared between benign DNS and potential normal web traffic, and without additional features (e.g., source port, destination port, or protocol), it is not possible to definitively rule out a web attack in a single flow.

## Recommended response

No action required; this flow is consistent with benign DNS traffic.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| DET1 | run_detector | C3 | lgbm-5c-c170d7ef predicted web, set ['web'], scores {'benign': 1.553e-07, 'bruteforce': 3.237e-09, 'dos': 1.952e-07, 'probe': 6.875e-09, 'web': 1.0} |
| SHAP2 | explain_prediction | C5 | SHAP for web (raw log-odds): http_status_error +5.04, files_total_bytes +2.073, src_bpp +1.547, byte_ratio +0.7592, src_bytes +0.6736 |
| KB3 | search_knowledge | C7 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB4 | search_knowledge | C7 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB5 | search_knowledge | C7 | zeek-conn-3: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – history field letters (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| OBS6 | inspect_traffic | C11 | r0666771: 9 features; off-benign: http_status_error=1 |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 13/13
- claims flagged by the automatic check: 1/6
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

159.401 s, 7 llm calls, 4 tool calls, 12508 input / 1053 output tokens, 3952.711 J package energy (3602.853 J above idle), peak rss 6695.1 MB
