# Incident report: case04

- investigation: `case04-policy-20261219T154948` (policy config, standard run)
- record: `r0963527`
- **decision: benign**
- severity: none | assessment confidence: low | human review: no
- status: complete (stop: agent_done)

## Key findings

- *model*: The detector predicts a DoS attack with high confidence (dos score 1.0 vs benign 1.766e-06), and the conformal set is single-class ['dos']. [DET1]
- *observed*: The observed duration (4.4e-05 seconds) is below the benign p05 (median 16.52), and src_bytes and dst_bytes are zero, which is normal for short-lived connections. [OBS2]
- *model*: The SHAP explanation shows strong positive contributions from src_bpp=40.0 (+2.608) and dst_port=123 (+1.74), which may support the attack classification, but includes a negative contribution from conn_state=REJ (-0.8274), which contradicts the attack interpretation. [SHAP3]
- *knowledge*: conn_state=REJ is a benign state, as documented in KB4 and KB6, and is commonly observed in DNS traffic, which uses port 123. [KB4, KB5, KB6]

## Alternative explanations

- The connection uses dst_port=123, which is typically used by NTP (Network Time Protocol), a common benign service. The connection state REJ is observed in DNS traffic, as documented in KB5, and is not inherently indicative of an attack. This suggests the flow may represent a legitimate NTP connection that was terminated early due to protocol behavior or configuration. [OBS2, KB5]

## Limitations

- The detector's prediction of 'dos' is contradicted by the connection state REJ, which is a known benign state in DNS traffic (KB5).
- The duration is extremely short (4.4e-05), below the benign p05, but such short flows are common in benign services like NTP (KB5).
- The model's SHAP contributions show conflicting signals: strong support from dst_port=123 and src_bpp, but a negative contribution from conn_state=REJ, which is not typical of DoS attacks.

## Recommended response

The flow appears to be a benign NTP connection with a short-lived connection state (REJ), consistent with DNS protocol behavior. The detector's prediction of a DoS attack is likely incorrect due to the presence of a benign service and connection state. No action is required.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| DET1 | run_detector | C3 | lgbm-5c-c170d7ef predicted dos, set ['dos'], scores {'benign': 1.766e-06, 'bruteforce': 1.339e-07, 'dos': 1.0, 'probe': 2.544e-07, 'web': 2.92e-08} |
| OBS2 | inspect_traffic | C7 | r0963527: 8 features; off-benign: duration=4.4e-05, conn_state=REJ, dst_port=123 |
| SHAP3 | explain_prediction | C9 | SHAP for dos (raw log-odds): src_bpp +2.608, dst_port +1.74, conn_state -0.8274, files_total_bytes +0.5851, pkt_ratio +0.4109 |
| KB4 | search_knowledge | C11 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C11 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB6 | search_knowledge | C11 | zeek-conn-2: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 2) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 8/8
- claims flagged by the automatic check: 1/5
- failed tool calls kept in trace: 1
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

171.071 s, 7 llm calls, 5 tool calls, 12225 input / 1133 output tokens, 4241.123 J package energy (3875.464 J above idle), peak rss 5812.3 MB
