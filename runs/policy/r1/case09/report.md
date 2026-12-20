# Incident report: case09

- investigation: `case09-policy-20261219T160706` (policy config, standard run)
- record: `r0499172`
- **decision: attack**, suspected class **probe**
- severity: medium | assessment confidence: high | human review: no
- status: complete (stop: agent_done)

## Key findings

- *model*: The detector predicts a probe attack with high confidence, as indicated by DET1: probe score 1.0, dos 2.287e-06, benign 1.377e-07; conformal set ['probe']. [DET1]
- *model*: SHAP analysis shows strong contributions to the probe prediction: duration=9.2e-05 (below benign p05, median 16.52, pct 0.5), conn_state=REJ (benign share 0.00022), src_bpp=44.0 (below benign p05, median 150.0, pct 2.0), dst_port=8042 (benign share 0.0). [SHAP2, OBS9]
- *knowledge*: The connection state REJ (REJECTED) indicates a connection attempt with no reply, which is consistent with probing behavior as described in KB3 and KB5. [KB3, KB5]
- *knowledge*: The destination port 8042 is outside the benign distribution and is not associated with standard benign services like DNS or mDNS, which are known to use ports 53 and 5353 respectively (KB4, KB8). This port is more likely to be used in active scanning, as described in KB6 and KB7. [KB6, KB7, KB8]
- *observed*: The observed duration and src_bpp are below benign percentiles, indicating a short-lived, low-bandwidth connection, consistent with a probing attack. [OBS9]

## Alternative explanations

- dst_port=8042 is not a standard web port and is not used by common benign services like DNS (port 53) or mDNS (port 5353). However, it could be a misconfigured service or a local application, which may explain why it appears in benign traffic. KB4 and KB8 describe DNS and mDNS, which are benign services, but do not cover port 8042, so this port may not be inherently malicious. [KB4, KB8]

## Limitations

- The port 8042 is not explicitly defined in known benign services, and its use in this context could be due to a misconfigured local service or a legitimate application, which introduces uncertainty about whether the flow is truly malicious.
- The detector's conformal set is single-class, but the model's prediction is based on features that are not always unique to attacks—such as short duration or REJ state, which can also appear in benign traffic under rare conditions.

## Recommended response

Block traffic from the source IP on port 8042 and monitor for further probing attempts. Implement rate limiting on connections with REJ state and short duration to mitigate potential scanning behavior.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| DET1 | run_detector | C3 | lgbm-5c-c170d7ef predicted probe, set ['probe'], scores {'benign': 1.377e-07, 'bruteforce': 6.848e-08, 'dos': 2.287e-06, 'probe': 1.0, 'web': 1.383e-08} |
| SHAP2 | explain_prediction | C5 | SHAP for probe (raw log-odds): duration +3.868, conn_state +3.373, src_bpp +1.664, dst_port +1.034, src_ip_bytes +0.7759 |
| KB3 | search_knowledge | C7 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB4 | search_knowledge | C7 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB5 | search_knowledge | C7 | zeek-conn-2: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 2) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB6 | search_knowledge | C9 | mitre-t1595-1: Active Scanning, Technique T1595 (MITRE ATT&CK v20.1) <https://attack.mitre.org/techniques/T1595/> |
| KB7 | search_knowledge | C9 | imperva-slowloris-1: What is Slowloris? \| Examples & Mitigation Techniques (Imperva Learning Center) <https://www.imperva.com/learn/ddos/slowloris/> |
| KB8 | search_knowledge | C9 | rfc6762-1: RFC 6762: Multicast DNS (Sections 2 and 3) (IETF RFC Editor) <https://www.rfc-editor.org/rfc/rfc6762> |
| OBS9 | inspect_traffic | C13 | r0499172: 8 features; off-benign: duration=9.2e-05, conn_state=REJ, src_bpp=44.0, dst_port=8042 |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 11/11
- claims flagged by the automatic check: 2/6
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

200.928 s, 8 llm calls, 5 tool calls, 15818 input / 1193 output tokens, 4977.135 J package energy (4536.489 J above idle), peak rss 5598.3 MB
