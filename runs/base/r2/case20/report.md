# Incident report: case20

- investigation: `case20-base-20261219T024053` (base config, standard run)
- record: `r0439613`
- **decision: insufficient_evidence**
- severity: none | assessment confidence: low | human review: yes
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed flow shows UDP on port 3478 with conn_state SF and history Dd, which is consistent with normal UDP connection behavior. [OBS1, KB4, KB5]
- *model*: The model assigns a raw score of -1.34 to the benign class, with strong SHAP contributions (e.g., 0.8315 for conn_state SF, 0.6017 for dst_port 3478), indicating that the benign class is well-supported by the features. [SHAP7]
- *model*: The model predicts 'dos' with a score of 0.3912, but the conformal set includes 'benign', 'bruteforce', and 'dos', indicating that the attack class is not uniquely supported. [DET2]
- *model*: The SHAP analysis for the 'dos' class shows opposing contributions (e.g., -0.5837 for conn_state SF, -0.2047 for duration), which contradict the expected behavior of a DoS attack, which typically involves prolonged or high-volume connections. [SHAP3]
- *knowledge*: Background services such as DNS over UDP are common and appear in benign traffic, and the observed values match known benign patterns. [KB4, KB6]

## Alternative explanations

- The observed flow has UDP on port 3478 with conn_state SF and history Dd, which Zeek documents as normal establishment and termination of a UDP connection. The SHAP contributions for benign (e.g., dst_port=3478, conn_state=SF) are strong and positive, indicating that the model sees this as a benign flow. This aligns with DNS traffic over UDP, a common background service, and is consistent with the Zeek documentation that SF denotes normal connection behavior. [OBS1, SHAP7, KB4, KB5]

## Limitations

- The detector's conformal set includes multiple classes ('benign', 'bruteforce', 'dos'), indicating uncertainty in classification.
- The SHAP contributions for the 'dos' class are negative or weak, contradicting typical attack signatures.
- The flow duration (0.285 seconds) is extremely short and within benign percentiles, inconsistent with sustained DoS attacks.
- No evidence of malicious payloads, error codes, or high-volume traffic supports an attack.

## Recommended response

No action required; this flow is consistent with benign background service traffic (e.g., DNS over UDP).

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r0439613: 13 features; off-benign: none |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted dos, set ['benign', 'bruteforce', 'dos'], scores {'benign': 0.269, 'bruteforce': 0.2183, 'dos': 0.3912, 'probe': 0.06289, 'web': 0.05861} |
| SHAP3 | explain_prediction | C7 | SHAP for dos (raw log-odds): conn_state -0.5837, o_syn +0.4771, files_total_bytes +0.3101, src_pkts -0.2417, src_bpp -0.2382 |
| KB4 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB5 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB6 | search_knowledge | C9 | zeek-conn-3: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – history field letters (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| SHAP7 | explain_prediction | C13 | SHAP for benign (raw log-odds): conn_state +0.8315, dst_port +0.6017, dst_bpp +0.5236, http_status_error +0.4392, duration +0.4169 |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 12/12
- claims flagged by the automatic check: 0/6
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: True
- overall valid: True

## Resources

361.795 s, 8 llm calls, 5 tool calls, 23070 input / 1195 output tokens, 8949.506 J package energy (8200.072 J above idle), peak rss 5830.5 MB
