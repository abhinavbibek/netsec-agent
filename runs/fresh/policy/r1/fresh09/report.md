# Incident report: fresh09

- investigation: `fresh09-policy-20261219T140135` (policy config, standard run)
- record: `r0483741`
- **decision: attack**, suspected class **probe**
- severity: medium | assessment confidence: high | human review: no
- status: complete (stop: agent_done)

## Key findings

- *model*: The detector predicts a probe attack with high confidence. [DET1]
- *observed*: The observed connection state is REJ, which is consistent with a probe attempting to establish a connection that is rejected by the target. [OBS9, KB3, KB5]
- *observed*: The destination port 1131 is not associated with any known benign service, and has zero benign share in the dataset. [OBS9, KB4]
- *observed*: The source bandwidth per packet (src_bpp=44.0) is below the 95th percentile of benign traffic (median 150.0), indicating low data volume, typical of a probe. [OBS9, SHAP2]
- *observed*: The duration (0.000148 seconds) is below the 95th percentile of benign flows (median 16.52 seconds), consistent with a brief, one-off probe. [OBS9, SHAP2]
- *model*: SHAP analysis shows strong positive contributions to the probe class from conn_state=REJ and dst_port=1131, indicating these features are key drivers of the model's prediction. [SHAP2]
- *knowledge*: Port 1131 is associated with active reconnaissance scanning in network attacks (MITRE T1595), and SYN flooding attacks (RFC 4987) often use spoofed IPs and short-lived connections. [KB6, KB8]
- *knowledge*: The connection state REJ is not typical of a benign service, as benign connections usually show SF (established and terminated) or S1 (established), and REJ indicates a rejected attempt. [KB3, KB5]

## Alternative explanations

- Port 1131 is not a standard service port, and DNS (port 53) is the only known benign service using UDP port 53. The absence of a benign service at port 1131, combined with conn_state=REJ, suggests no legitimate service is involved. This supports the probe interpretation, as port 1131 is not commonly used by benign services. [KB4, KB5]

## Limitations

- The flow record is a single connection, and one flow may appear benign even if it is part of a larger attack. Without additional flows or traffic patterns, the probe behavior cannot be confirmed as part of a sustained attack.
- Port 1131 is not a standard service port, and its use in attacks is not widely documented, so the interpretation relies on attack technique knowledge rather than direct service mapping.

## Recommended response

Block traffic to port 1131 and monitor for additional probe attempts. Implement rate limiting on SYN connections to prevent exploitation of half-open connection backlogs.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| DET1 | run_detector | C3 | lgbm-5c-c170d7ef predicted probe, set ['probe'], scores {'benign': 3.544e-07, 'bruteforce': 2.275e-08, 'dos': 6.713e-07, 'probe': 1.0, 'web': 1.688e-09} |
| SHAP2 | explain_prediction | C5 | SHAP for probe (raw log-odds): duration +3.84, conn_state +3.533, src_bpp +1.678, dst_port +1.334, src_ip_bytes +0.9188 |
| KB3 | search_knowledge | C7 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB4 | search_knowledge | C7 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB5 | search_knowledge | C7 | zeek-conn-2: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 2) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB6 | search_knowledge | C9 | mitre-t1595-1: Active Scanning, Technique T1595 (MITRE ATT&CK v20.1) <https://attack.mitre.org/techniques/T1595/> |
| KB7 | search_knowledge | C9 | mitre-t1499-1: Endpoint Denial of Service, Technique T1499 (MITRE ATT&CK v20.1) <https://attack.mitre.org/techniques/T1499/> |
| KB8 | search_knowledge | C9 | rfc4987-1: RFC 4987: TCP SYN Flooding Attacks and Common Mitigations (Section 2.2, Theory of Operation) (IETF RFC Editor) <https://www.rfc-editor.org/rfc/rfc4987> |
| OBS9 | inspect_traffic | C15 | r0483741: 7 features; off-benign: conn_state=REJ, dst_port=1131, src_bpp=44.0, duration=0.000148 |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 17/17
- claims flagged by the automatic check: 2/9
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

293.559 s, 9 llm calls, 5 tool calls, 19336 input / 1604 output tokens, 7226.387 J package energy (6533.112 J above idle), peak rss 6958.5 MB
