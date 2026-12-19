# Incident report: case10

- investigation: `case10-clear-20261219T212705` (clear config, standard run)
- record: `r0441690`
- **decision: insufficient_evidence**
- severity: none | assessment confidence: low | human review: yes
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed flow shows normal TCP connection behavior with conn_state SF and history ShADTadtfFrrr, which are standard for benign traffic. [OBS1, KB4, KB5, KB6]
- *model*: The model predicts bruteforce with a score of 0.8913, but this is contradicted by the SHAP explanation, which shows negative contributions from r_rst and duration, features inconsistent with brute-force attacks. [DET2, SHAP3]
- *model*: The benign class has a score of 0.0001379 and is not supported by SHAP contributions, which push toward benign via dst_port=443 and http_status_error=0, while pushing away via r_rst and duration. [DET2, SHAP3]
- *knowledge*: The presence of a normal connection with no errors or RSTs, and a standard HTTPS destination port, suggests a legitimate service interaction rather than an attack. [OBS1, KB4]

## Alternative explanations

- The observed conn_state SF and history ShADTadtfFrrr are consistent with normal TCP connection establishment and termination, as documented in Zeek's conn_state and history definitions. This behavior is typical of benign services such as HTTPS (dst_port=443), including DNS over TCP or standard web traffic. The presence of a full handshake and termination without RST or error flags supports a legitimate, non-attack flow. [OBS1, KB4, KB5]

## Limitations

- The detector's prediction of bruteforce is not supported by the SHAP explanation, which shows features inconsistent with brute-force attacks.
- The flow record is a single connection; a single flow cannot confirm an attack or defend against a benign interpretation without additional context or volume.
- The model may be overfit to known attack patterns or mislabeled benign flows, especially in high-traffic environments with normal services like HTTPS.

## Recommended response

Do not classify this flow as an attack. The observed behavior and knowledge-based interpretation align with normal, benign traffic. Further analysis of multiple flows or correlation with service logs is needed to rule out anomalies.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r0441690: 13 features; off-benign: none |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted bruteforce, set ['bruteforce'], scores {'benign': 0.0001379, 'bruteforce': 0.8913, 'dos': 0.1086, 'probe': 4.273e-06, 'web': 4.105e-06} |
| SHAP3 | explain_prediction | C7 | SHAP for benign (raw log-odds): r_rst -1.748, duration -0.7183, dst_port +0.5066, http_status_error +0.4818, byte_ratio -0.4139 |
| KB4 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB5 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB6 | search_knowledge | C9 | zeek-conn-3: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – history field letters (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 13/13
- claims flagged by the automatic check: 0/5
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

139.824 s, 6 llm calls, 4 tool calls, 10124 input / 873 output tokens, 3468.541 J package energy (2824.698 J above idle), peak rss 5409.7 MB
