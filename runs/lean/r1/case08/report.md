# Incident report: case08

- investigation: `case08-lean-20261218T205552` (lean config, standard run)
- record: `r0500917`
- **decision: attack**, suspected class **probe**
- severity: low | assessment confidence: medium | human review: no
- status: complete (stop: agent_done)

## Key findings

- *model*: The flow exhibits probe-like behavior as indicated by the detector's prediction and supporting features. [DET2, SHAP3]
- *observed*: The duration (7.4e-05) is extremely short, below the benign median (16.52), and contributes significantly to the probe classification. [OBS1, SHAP3]
- *knowledge*: The connection state REJ (reset) and history Sr (SYN followed by RST) are consistent with a probe attempting to establish a connection that is rejected by the target service. [OBS1, KB4, KB6]
- *observed*: The destination port 43446 is non-standard and not associated with common benign services, increasing suspicion of probing behavior. [OBS1, KB5]
- *observed*: The source byte and packet counts are minimal (0.0), which is typical of a probe rather than a data transfer. [OBS1, SHAP3]

## Alternative explanations

- The connection state REJ and history Sr indicate a TCP reset due to a SYN packet without ACK (S), followed by a RST (r), which is typical in DNS or other service discovery traffic. KB4 and KB5 explain that conn_state=REJ and history=Sr are common in DNS or UDP-based service probing, where a service does not respond, leading to a reset. This suggests a benign service discovery flow rather than an attack. [OBS1, KB4, KB5]

## Limitations

- The benign explanation in KB4 and KB5 suggests that REJ and Sr history may occur during normal DNS or service discovery, which could indicate a legitimate flow rather than an attack.
- The detector's conformal set contains only 'probe', so no other attack class is considered, but the model does not rule out benign service discovery.

## Recommended response

Block or log the flow as a probe, given the model and feature-level evidence, though further context (e.g., source IP, port range, frequency) is needed to confirm it is malicious.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r0500917: 13 features; off-benign: conn_state=REJ, dst_port=43446, duration=7.4e-05, src_bpp=44.0 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted probe, set ['probe'], scores {'benign': 5.398e-09, 'bruteforce': 2.706e-08, 'dos': 2.072e-07, 'probe': 1.0, 'web': 4.127e-10} |
| SHAP3 | explain_prediction | C7 | SHAP for probe (raw log-odds): duration +3.834, conn_state +3.288, dst_port +3.048, src_bpp +1.501, src_bytes +0.505 |
| KB4 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB6 | search_knowledge | C9 | zeek-conn-3: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – history field letters (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 14/14
- claims flagged by the automatic check: 0/6
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

133.763 s, 6 llm calls, 4 tool calls, 9491 input / 884 output tokens, 3308.943 J package energy (2893.912 J above idle), peak rss 4166.6 MB
