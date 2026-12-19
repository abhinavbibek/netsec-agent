# Incident report: case10

- investigation: `case10-lean-20261219T012629` (lean config, standard run)
- record: `r0441690`
- **decision: benign**
- severity: none | assessment confidence: low | human review: yes
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed behavior shows a standard SSL connection with conn_state=SF and dst_port=443, which is typical of legitimate web traffic. [OBS1, KB4]
- *model*: The model predicts a bruteforce attack with high confidence (score 0.8913), but SHAP analysis shows no significant support for the benign class, with only minor contributions from dst_port=443 and http_status_error=0. [DET2, SHAP3]
- *knowledge*: The presence of conn_state=SF in a service=ssl flow is consistent with a benign, legitimate connection as documented in Zeek's Conn::Info record (KB4). [OBS1, KB4]
- *model*: The model's prediction of bruteforce is not supported by the observed features or SHAP contributions, which show no signs of repeated attempts, high packet rates, or error codes typical of brute-force attacks. [DET2, SHAP3]
- *knowledge*: Background services such as DNS over UDP (KB5) may appear in normal traffic, and the absence of anomalous patterns in this flow suggests it is not an attack. [KB5]

## Alternative explanations

- The observed conn_state=SF and service=ssl are consistent with a legitimate SSL/TLS connection. Zeek documentation (KB4) confirms that SF indicates normal establishment and termination of a TCP connection, which is typical for secure web services like HTTPS. This behavior is expected in benign traffic, such as a user browsing a website. [OBS1, KB4]
- The model predicts 'bruteforce' with a score of 0.8913, but SHAP analysis shows only minimal support for the benign class, with contributions of -1.748 (rst), -0.7183 (duration), +0.5066 (dst_port=443), and +0.4818 (http_status_error=0). The absence of any significant positive SHAP contribution for features associated with brute-force attacks (e.g., repeated connection attempts, high packet rate, or error codes) suggests the model's prediction may not align with actual observed behavior. [DET2, SHAP3]

## Limitations

- The detector's prediction of 'bruteforce' is not supported by SHAP contributions, which show minimal support for the benign class and no features associated with brute-force attacks.
- The model's conformal set contains only 'bruteforce', but the observed behavior (conn_state=SF, service=ssl) is consistent with benign traffic as per Zeek documentation (KB4).
- No evidence of probing, DoS, or web attack patterns (e.g., high packet rates, repeated errors) is present in the flow record.

## Recommended response

The flow is classified as benign due to consistent observed behavior with known legitimate traffic patterns and absence of attack indicators. The model's prediction of bruteforce is not justified by the actual flow data or SHAP analysis. Human review is recommended to validate the model's confidence in this case.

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
- cited evidence ids resolving: 13/13
- claims flagged by the automatic check: 0/7
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

151.228 s, 6 llm calls, 4 tool calls, 9056 input / 1172 output tokens, 3748.619 J package energy (3436.683 J above idle), peak rss 7949.1 MB
