# Incident report: case10

- investigation: `case10-policy-20261219T161029` (policy config, standard run)
- record: `r0441690`
- **decision: attack**, suspected class **bruteforce**
- severity: low | assessment confidence: medium | human review: no
- status: complete (stop: agent_done)

## Key findings

- *model*: The detector predicts a bruteforce attack with high confidence (0.8913) and a conformal set containing only 'bruteforce'. [DET1]
- *model*: The model attributes a strong positive contribution to bruteforce via SSL service (+1.962), duration (+1.604), and source byte rate (+0.8051), but these features are also common in normal SSL traffic. [SHAP2]
- *observed*: Observed values for service (SSL), duration (16.33), src_bpp (75.27), hist_len (13), http_status_error (0), dst_ip_bytes (9326), byte_ratio (10.35), and src_bytes (375.0) are all within normal ranges and consistent with benign SSL traffic. [OBS3]
- *knowledge*: Zeek documentation confirms that SSL connections with state SF represent normal establishment and termination, and that the history field records handshake states (e.g., SYN, ACK, data), which are standard in benign TLS sessions. [KB4, KB6]
- *knowledge*: The presence of a DNS connection over UDP on port 53 (as noted in KB5) suggests that the edge server may be serving legitimate services, and such background traffic is common in benign environments. [KB5]

## Alternative explanations

- The service is SSL, which is a common benign service. The connection state is SF, which corresponds to normal establishment and termination as defined in KB6. The history field (hist_len=13) and protocol behavior (e.g., SYN/ACK handshake) are consistent with standard SSL/TLS handshakes. This indicates that the flow is a legitimate, benign SSL connection, possibly for a web service or internal application. [OBS3, KB4, KB5]

## Limitations

- The model's prediction of bruteforce is based on features such as SSL service and high byte rate, which are common in both benign and attack flows. Without additional evidence (e.g., repeated attempts, failed login patterns, or connection rate spikes), the prediction may be a false positive.
- The connection state (SF) and history (hist_len=13) are consistent with normal SSL/TLS handshakes, but the model does not account for the absence of errors (http_status_error=0), which could be a sign of a successful or normal session rather than an attack.
- No evidence of repeated connection attempts, rate spikes, or failed authentication responses is present in the flow record, which would support a brute-force attack.

## Recommended response

Monitor for repeated connection attempts to the same service or port. If similar flows show high frequency or error patterns, escalate to a full investigation. Otherwise, treat this flow as a low-severity anomaly in normal SSL traffic.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| DET1 | run_detector | C3 | lgbm-5c-c170d7ef predicted bruteforce, set ['bruteforce'], scores {'benign': 0.0001379, 'bruteforce': 0.8913, 'dos': 0.1086, 'probe': 4.273e-06, 'web': 4.105e-06} |
| SHAP2 | explain_prediction | C5 | SHAP for bruteforce (raw log-odds): service +1.962, duration +1.604, src_bpp +0.8051, hist_len +0.7596, http_status_error +0.6177 |
| OBS3 | inspect_traffic | C7 | r0441690: 8 features; off-benign: none |
| KB4 | search_knowledge | C9 | zeek-conn-3: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – history field letters (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB6 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 9/9
- claims flagged by the automatic check: 0/6
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

158.854 s, 6 llm calls, 4 tool calls, 10008 input / 1111 output tokens, 3938.32 J package energy (3589.944 J above idle), peak rss 5978.8 MB
