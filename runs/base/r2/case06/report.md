# Incident report: case06

- investigation: `case06-base-20261219T005003` (base config, standard run)
- record: `r1008087`
- **decision: insufficient_evidence**
- severity: none | assessment confidence: low | human review: yes
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed conn_state is RSTR, which is a normal termination event in benign HTTP connections. [OBS1, KB4]
- *model*: The model predicts 'dos' with a score of 1.0 and a conformal set of ['dos'], but this is contradicted by the benign context of the service and connection state. [DET2, SHAP3]
- *model*: The SHAP contribution of 2.313 for 'conn_state' RSTR supports the model's prediction, but the contribution of -0.3382 for 'src_bpp' opposes it, indicating conflicting feature behavior. [SHAP3]
- *observed*: The service is HTTP on port 8080, a common benign service, and all other features are within benign percentiles, as per OBS1. [OBS1, KB6]
- *observed*: The history field 'ShADTar' indicates a standard handshake and data flow, consistent with normal HTTP traffic as described in KB5. [OBS1, KB5]

## Alternative explanations

- The observed conn_state value 'RSTR' (Responder sent a RST) is a normal termination event, as documented in KB4. In benign services like HTTP, RSTR can occur during normal connection termination. The history field 'ShADTar' (as per KB5) indicates a handshake, data, and termination sequence, consistent with standard HTTP traffic. This supports a benign interpretation of the flow. [OBS1, KB4, KB5]
- The model predicts 'dos' with a score of 1.0 and a conformal set of ['dos'], supported by SHAP contributions such as 2.313 for 'conn_state' RSTR. However, SHAP contributions do not imply real-world causality; the model may be overfitting to common benign patterns. The opposing SHAP contribution of -0.3382 for 'src_bpp' suggests a feature that contradicts the attack hypothesis, indicating model uncertainty. [OBS1, DET2, SHAP3]

## Limitations

- The model's prediction of 'dos' is based on a feature (RSTR) that is common in benign connections, and SHAP contributions do not reflect real-world causality.
- The detector's conformal set includes only 'dos', but the observed values (e.g., service, duration, bytes) are within benign ranges, and the connection state is documented as normal in benign services.
- Background services like HTTP on port 8080 are common and benign, and the flow's behavior aligns with typical benign traffic patterns as described in KB6.

## Recommended response

Human review is required to validate whether the RSTR event is part of a normal termination or an attack vector. The model's prediction of 'dos' is not supported by the observed values and contradicts the known behavior of benign HTTP connections.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r1008087: 13 features; off-benign: none |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted dos, set ['dos'], scores {'benign': 2.404e-06, 'bruteforce': 1.466e-07, 'dos': 1.0, 'probe': 7.338e-07, 'web': 1.627e-07} |
| SHAP3 | explain_prediction | C7 | SHAP for dos (raw log-odds): conn_state +2.313, is_GET_mthd +0.956, src_bytes +0.862, files_total_bytes +0.4957, dst_bpp +0.4149 |
| KB4 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | zeek-conn-3: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – history field letters (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB6 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 15/15
- claims flagged by the automatic check: 0/7
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

299.674 s, 6 llm calls, 4 tool calls, 14726 input / 1143 output tokens, 7416.438 J package energy (6557.323 J above idle), peak rss 9413.7 MB
