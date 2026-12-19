# Incident report: case04

- investigation: `case04-base-20261218T201842` (base config, standard run)
- record: `r0963527`
- **decision: attack**, suspected class **dos**
- severity: low | assessment confidence: medium | human review: no
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed connection state is REJ, which is extremely rare in benign traffic (benign_share: 0.00022) and is present in OBS1. [OBS1, KB4]
- *observed*: The destination port 123 is rare in benign traffic (benign_share: 0.00176) and is present in OBS1. [OBS1, KB4]
- *model*: The model predicts 'dos' with a score of 1.0 and a conformal set of only 'dos' (DET2), indicating high confidence in this class. [DET2]
- *model*: SHAP analysis shows that 'src_bpp' (value: 40.0) and 'dst_port' (value: 123) contribute positively to the 'dos' prediction (SHAP3), while 'duration' (value: 4.4e-05) and 'conn_state' (value: REJ) contribute negatively, indicating conflicting features. [SHAP3]
- *knowledge*: Zeek documentation (KB4) defines 'REJ' as a connection attempt rejected, which is consistent with denial-of-service behavior, but also notes that such states may occur in normal service interactions. [KB4]
- *knowledge*: Zeek documentation (KB5) explains that UDP connections use 'SF' for normal establishment and termination, and that UDP lacks state, so a REJ in UDP context may not indicate an attack but a benign service interaction. [KB5]
- *knowledge*: Zeek documentation (KB6) lists 'REJ' as a state where a connection attempt is rejected, which may be part of normal service behavior or a misclassification. [KB6]

## Alternative explanations

- The destination port 123 is rare in benign traffic, but DNS typically uses port 53. Port 123 is associated with NTP (Network Time Protocol), which is a benign service. The connection state REJ may reflect a rejected NTP request, not an attack. Zeek's documentation on UDP connections notes that 'SF' indicates normal establishment and termination, and that UDP has no concept of state, so a REJ in UDP context may be a misclassification or benign service interaction. [OBS1, KB5]

## Limitations

- The model's prediction of 'dos' is based on a single flow with a short duration (4.4e-05 seconds), which may not represent a sustained attack.
- The feature 'src_bpp' (40.0) is below the benign p05 (48.17), suggesting low bandwidth, which contradicts typical DoS behavior, and may indicate a benign service interaction.
- Port 123 is associated with NTP, a benign service, and the presence of REJ may reflect a rejected NTP request rather than an attack.
- The SHAP analysis shows opposing contributions from 'duration' and 'conn_state', indicating internal model conflict and uncertainty in the causal interpretation.

## Recommended response

The flow shows signs consistent with a denial-of-service attack, but the evidence is mixed. The connection state REJ and port 123 are rare in benign traffic, and the model confidently predicts 'dos'. However, port 123 is associated with NTP, a benign service, and the short duration and low bandwidth suggest a non-attack origin. The model's prediction is supported by some features but contradicted by others. A human review is recommended to verify whether this is a legitimate attack or a misclassified benign service interaction.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r0963527: 13 features; off-benign: conn_state=REJ, dst_port=123, duration=4.4e-05, src_bpp=40.0 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted dos, set ['dos'], scores {'benign': 1.766e-06, 'bruteforce': 1.339e-07, 'dos': 1.0, 'probe': 2.544e-07, 'web': 2.92e-08} |
| SHAP3 | explain_prediction | C7 | SHAP for dos (raw log-odds): src_bpp +2.608, dst_port +1.74, conn_state -0.8274, files_total_bytes +0.5851, pkt_ratio +0.4109 |
| KB4 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB6 | search_knowledge | C9 | zeek-conn-2: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 2) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 11/11
- claims flagged by the automatic check: 0/8
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

311.392 s, 6 llm calls, 4 tool calls, 14548 input / 1248 output tokens, 7706.432 J package energy (6740.265 J above idle), peak rss 8606.1 MB
