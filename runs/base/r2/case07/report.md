# Incident report: case07

- investigation: `case07-base-20261219T005813` (base config, standard run)
- record: `r1277734`
- **decision: attack**, suspected class **dos**
- severity: medium | assessment confidence: medium | human review: no
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed connection state is S1, which in Zeek documentation (KB4) is defined as a connection established and not terminated, with no byte counts in the summary. This is distinct from SF (normal establishment and termination) and is consistent with a half-open connection. [OBS1, KB4]
- *observed*: The history field 'Sh' indicates that the originator sent a SYN followed by a FIN without receiving a SYN-ACK, as defined in KB6. This is a known pattern in half-open connections and is often exploited in DoS attacks to consume server resources. [OBS1, KB6]
- *model*: The model predicts 'dos' with a score of 0.9511 and a conformal set of only 'dos', indicating high confidence in the classification, supported by SHAP contributions showing strong support from conn_state S1 and service '-', and opposition from src_bpp and src_pkts. [DET2, SHAP3]
- *observed*: The observed values for src_bytes, dst_bytes, and src_pkts are all low (0.0, 0.0, 4), which are within benign percentiles (6.0%, 10.0%, 23.0%), suggesting limited data transfer and low activity, which is typical of benign background services. [OBS1]
- *model*: The model's SHAP contribution for conn_state S1 is +1.626, which strongly supports the 'dos' class, while contributions from src_bpp and src_pkts are negative, indicating that these features oppose the prediction. This suggests the model is sensitive to connection state and flow characteristics. [SHAP3]
- *knowledge*: The presence of a half-open connection (Sh) and the absence of data transfer (src_bytes=0, dst_bytes=0) are consistent with a DoS attack pattern, as described in KB6, where such connections can be used to exhaust server resources without actual service delivery. [KB6]
- *observed*: The connection to port 443 (HTTPS) is common in benign traffic (OBS1), and the service field is '-', which is common in benign flows (OBS1), suggesting the flow may be part of a legitimate service, such as a web server or background service. [OBS1]

## Alternative explanations

- The connection state S1 and history Sh, as defined in KB5, indicate a half-open connection where the originator sent a SYN followed by a FIN without receiving a SYN-ACK. This is consistent with normal DNS or UDP traffic, where the connection is established and terminated without full handshake completion. In such cases, the flow may represent benign background service activity, especially if the service is DNS or a lightweight protocol with no data transfer. [OBS1, KB5]
- The Zeek documentation in KB4 and KB6 defines S1 as a connection established and not terminated, with no byte counts in the summary. This is distinct from SF (normal establishment and termination), which would show byte counts. The history 'Sh' in KB6 specifically describes a half-open connection due to a SYN followed by a FIN without a SYN-ACK. This pattern is not inherently malicious but may be exploited in DoS attacks to consume resources. However, the absence of data transfer (src_bytes=0, dst_bytes=0) and low packet counts (src_pkts=4, dst_pkts=12) suggests limited activity, which is typical of benign background services. [OBS1, KB4, KB6]

## Limitations

- The flow has no data transfer (src_bytes=0, dst_bytes=0), which is typical of benign background services such as DNS or NTP, as noted in KB5. Without actual payload or service interaction, the attack is not confirmed.
- The model's prediction is based on a single flow and does not account for temporal patterns or volume of similar flows, which are needed to confirm a DoS attack.
- The SHAP contributions do not establish causality; they only show feature importance in the model, not real-world cause. A low src_bpp and src_pkts may be benign, not indicative of attack.

## Recommended response

Monitor for additional flows with similar patterns and increased volume. If multiple flows exhibit half-open connections with high frequency and no data transfer, escalate to high severity. Otherwise, treat as a low-risk benign background service.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r1277734: 13 features; off-benign: none |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted dos, set ['dos'], scores {'benign': 0.04886, 'bruteforce': 1.579e-06, 'dos': 0.9511, 'probe': 1.556e-07, 'web': 2.927e-07} |
| SHAP3 | explain_prediction | C7 | SHAP for dos (raw log-odds): conn_state +1.626, src_bpp -0.6393, files_total_bytes +0.3004, src_pkts -0.2245, duration +0.151 |
| KB4 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB6 | search_knowledge | C9 | zeek-conn-2: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 2) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 15/15
- claims flagged by the automatic check: 1/9
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

365.757 s, 6 llm calls, 4 tool calls, 14529 input / 1429 output tokens, 9069.172 J package energy (8314.734 J above idle), peak rss 4801.4 MB
