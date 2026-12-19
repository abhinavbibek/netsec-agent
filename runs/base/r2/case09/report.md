# Incident report: case09

- investigation: `case09-base-20261219T011408` (base config, standard run)
- record: `r0499172`
- **decision: attack**, suspected class **probe**
- severity: low | assessment confidence: medium | human review: no
- status: complete (stop: agent_done)

## Key findings

- *observed*: The connection state is REJ, which is rare in benign traffic (OBS1, KB4). [OBS1, KB4]
- *model*: The destination port 8042 is rare in benign traffic (OBS1), and the model assigns a high score to the probe class (DET2, SHAP3). [OBS1, DET2, SHAP3]
- *model*: The model's prediction is supported by SHAP contributions from duration, conn_state, and dst_port (SHAP3), all of which are in the direction of a probe. [SHAP3]
- *observed*: The duration is below the benign p05 (OBS1), and src_bytes and dst_bytes are zero, which may indicate a minimal or non-interactive flow (OBS1). [OBS1]
- *knowledge*: The connection state REJ is defined in KB4 as a rejected connection attempt, consistent with probing behavior. [KB4]
- *knowledge*: The observation of a connection on port 8042 is inconsistent with common benign services, and such ports are not typically used for standard services (OBS1, KB5). [OBS1, KB5]
- *model*: The SHAP contribution from src_bpp (44.0) is below the benign p05 (SHAP3), indicating a low bandwidth flow, which is typical of probing (SHAP3). [SHAP3]

## Alternative explanations

- The connection state REJ and destination port 8042 are rare in benign traffic, but DNS over UDP on port 53 is a common benign service. The observation of a connection with REJ state and port 8042 may reflect a legitimate DNS probe or a misconfigured service, especially if the flow is part of normal DNS discovery or a background service. Zeek's documentation notes that UDP has no concept of state, and SF indicates normal establishment and termination, suggesting that a REJ state on a non-standard port may not be inherently malicious. [OBS1, KB5]
- The model assigns a high score to the probe class, with SHAP contributions from duration, conn_state, and dst_port all supporting this. However, the duration is below the benign p05, and src_bytes and dst_bytes are zero, which may indicate a minimal or non-interactive flow. The conn_state REJ is explicitly defined in KB4 as a rejected connection attempt, which is consistent with probing behavior but not necessarily malicious. [OBS1, SHAP3, KB4]

## Limitations

- The benign share for service is only 0.171, indicating that the service field is not informative, and the flow may represent a background service or misconfiguration.
- The model's prediction is based on a single flow and does not account for context such as the source IP or the full session history.
- The connection state REJ may be due to firewall rules or misconfiguration, not necessarily an attack (KB4).

## Recommended response

The flow is classified as a probe due to the REJ connection state, destination port 8042, and low bandwidth characteristics. However, the possibility of a benign service or misconfiguration on a non-standard port cannot be ruled out. Further analysis of the source IP and full session context is recommended before concluding an attack.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r0499172: 13 features; off-benign: conn_state=REJ, dst_port=8042, duration=9.2e-05, src_bpp=44.0 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted probe, set ['probe'], scores {'benign': 1.377e-07, 'bruteforce': 6.848e-08, 'dos': 2.287e-06, 'probe': 1.0, 'web': 1.383e-08} |
| SHAP3 | explain_prediction | C7 | SHAP for probe (raw log-odds): duration +3.868, conn_state +3.373, src_bpp +1.664, dst_port +1.034, src_ip_bytes +0.7759 |
| KB4 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB6 | search_knowledge | C9 | zeek-conn-2: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 2) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 16/16
- claims flagged by the automatic check: 0/9
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

297.737 s, 6 llm calls, 4 tool calls, 14486 input / 1191 output tokens, 7368.063 J package energy (6753.927 J above idle), peak rss 6661.1 MB
