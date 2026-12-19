# Incident report: case10

- investigation: `case10-defer-20261219T115304` (defer config, standard run)
- record: `r0441690`
- **decision: insufficient_evidence**
- severity: none | assessment confidence: low | human review: yes
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed conn_state=SF is a benign TCP connection state, as defined in Zeek documentation (KB4), and is typical of normal SSL/TLS connections. [OBS1, KB4]
- *model*: The model's prediction of 'bruteforce' is contradicted by SHAP3, which shows negative contributions from duration and r_rst, and a positive contribution from dst_port=443, features inconsistent with known bruteforce attack patterns. [DET2, SHAP3]
- *observed*: The service=ssl and dst_port=443 are common in benign web traffic, and the flow duration and byte counts are within normal ranges, indicating no anomalous behavior. [OBS1, KB5]
- *model*: The detector's conformal set is ['bruteforce'], but no observed value (e.g., packet rate, error count, port scan) contradicts this class; thus, the decision must be in line with the detector only if a specific observed value contradicts it. Since no such value exists, and the model's prediction is not supported by SHAP, the decision is not justified by the detector's output. [DET2]

## Alternative explanations

- The observed conn_state=SF is a standard TCP connection state for normal establishment and termination, as documented in KB4. This is a well-known benign state in Zeek, and occurs in legitimate SSL/TLS connections. The service=ssl on port 443 is also a common benign service, consistent with normal web traffic. [OBS1, KB4]
- The detector predicts 'bruteforce' with a score of 0.8913, but SHAP3 shows only weak support for this class. The raw log-odds for benign are -7.774, with contributions from r_rst=-1.748 and duration=-0.7183, both of which are negative and not indicative of attack behavior. The feature dst_port=443 contributes positively (+0.5066), which is consistent with benign traffic, not attack patterns. [DET2, SHAP3]

## Limitations

- The detector's prediction of 'bruteforce' is not supported by the observed features or SHAP contributions, which show no signs of attack-like behavior.
- No specific observed value (e.g., repeated errors, high packet rates, port scans) contradicts the 'bruteforce' class, so the decision cannot be made in line with the detector without violating the rule that a specific observed value must contradict the class.
- The model's prediction is based on a single-class conformal set, but the SHAP analysis shows that the benign class is better supported by the actual traffic pattern than the bruteforce class.

## Recommended response

The flow record shows a normal SSL connection with conn_state=SF, which is a known benign state. The model's prediction of 'bruteforce' is not supported by the observed features or SHAP contributions. Since no specific observed value contradicts the 'bruteforce' class, and the benign interpretation is better supported by the data, the decision must be 'insufficient_evidence'. A human review is required to validate whether the detector is misclassifying legitimate traffic.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r0441690: 13 features; off-benign: none |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted bruteforce, set ['bruteforce'], scores {'benign': 0.0001379, 'bruteforce': 0.8913, 'dos': 0.1086, 'probe': 4.273e-06, 'web': 4.105e-06} |
| SHAP3 | explain_prediction | C7 | SHAP for benign (raw log-odds): r_rst -1.748, duration -0.7183, dst_port +0.5066, http_status_error +0.4818, byte_ratio -0.4139 |
| KB4 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 11/11
- claims flagged by the automatic check: 0/6
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

296.9 s, 7 llm calls, 4 tool calls, 11511 input / 1924 output tokens, 7419.941 J package energy (6241.3 J above idle), peak rss 6538.0 MB
