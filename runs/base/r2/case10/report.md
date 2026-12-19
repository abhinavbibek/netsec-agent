# Incident report: case10

- investigation: `case10-base-20261219T012141` (base config, standard run)
- record: `r0441690`
- **decision: insufficient_evidence**
- severity: none | assessment confidence: medium | human review: yes
- status: complete (stop: agent_done)

## Key findings

- *observed*: The flow exhibits typical benign behavior in all observed features, with all values within the benign percentile ranges defined in OBS1. [OBS1]
- *model*: The model predicts 'bruteforce' with a score of 0.8913, and the conformal set contains only 'bruteforce' (DET2), indicating high confidence in this classification. [DET2, SHAP3]
- *model*: The SHAP contributions show that features such as 'service: ssl', 'duration', and 'src_bpp' support the 'bruteforce' prediction, but these are also common in normal SSL traffic as per KB4 and KB5. [SHAP3, KB4, KB5]
- *knowledge*: The Zeek documentation in KB4 and KB5 confirms that 'conn_state SF' indicates a normal, established connection, which is consistent with benign service behavior, not an attack. [KB4, KB5]
- *knowledge*: The model's prediction of 'bruteforce' is contradicted by the observed connection state and traffic pattern, which are consistent with normal SSL communication as defined in KB6. [SHAP3, KB6]

## Alternative explanations

- The observed conn_state value 'SF' in OBS1 corresponds to 'Normal establishment and termination' as defined in KB4 and KB5. This is a standard behavior for legitimate SSL/TLS connections, such as those used by web services. The presence of SSL service and a normal connection state, with no errors or anomalies, aligns with benign traffic patterns. KB5 explicitly states that in UDP contexts, SF means 'normal establishment and termination', reinforcing that this is not an attack signature. [OBS1, KB4, KB5]

## Limitations

- The model's prediction of 'bruteforce' is based on feature contributions that are also common in benign SSL traffic, and the SHAP values do not indicate real-world attack behavior.
- The detector's conformal set contains only 'bruteforce', yet the observed connection state (SF) and service (ssl) are standard for benign connections as per KB4 and KB5.
- No error or anomaly is observed in the http_status_error (value 0) or other indicators of attack, which are within benign bounds (OBS1).

## Recommended response

The flow appears to be a legitimate SSL connection with normal establishment and termination (conn_state SF), as documented in KB4 and KB5. The model's prediction of 'bruteforce' is not supported by real-world traffic behavior and is contradicted by the Zeek documentation. Therefore, the case cannot be confidently classified as an attack. A human review is required to validate whether the model is misclassifying benign traffic or if there is an underlying anomaly not captured in the current features.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r0441690: 13 features; off-benign: none |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted bruteforce, set ['bruteforce'], scores {'benign': 0.0001379, 'bruteforce': 0.8913, 'dos': 0.1086, 'probe': 4.273e-06, 'web': 4.105e-06} |
| SHAP3 | explain_prediction | C7 | SHAP for bruteforce (raw log-odds): service +1.962, duration +1.604, src_bpp +0.8051, hist_len +0.7596, http_status_error +0.6177 |
| KB4 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB6 | search_knowledge | C9 | zeek-conn-2: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 2) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 13/13
- claims flagged by the automatic check: 0/6
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

286.071 s, 6 llm calls, 4 tool calls, 14724 input / 1091 output tokens, 7080.12 J package energy (6490.047 J above idle), peak rss 7609.9 MB
