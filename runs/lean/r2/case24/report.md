# Incident report: case24

- investigation: `case24-lean-20261219T032155` (lean config, standard run)
- record: `r1408596`
- **decision: benign**
- severity: none | assessment confidence: low | human review: yes
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed service is DNS, which is a standard benign service, as confirmed by OBS1 and KB4. [OBS1, KB4]
- *observed*: The connection state SF is normal for DNS over UDP, as documented in KB5 and confirmed by KB4. [OBS1, KB5]
- *model*: The model predicts 'dos' with a score of 0.41, but includes 'benign' in its conformal set (DET2), indicating uncertainty and the possibility of benign activity. [DET2]
- *model*: The SHAP explanation supports benign with strong contributions from service=dns (+1.139), dst_port=53 (+0.5354), and http_status_error=0 (+0.5491), indicating that the model attributes the benign classification to expected DNS behavior. [SHAP3]
- *model*: The presence of a benign class in the conformal set (DET2) and the strong SHAP support for benign features (SHAP3) contradicts the model's prediction of 'dos' as the primary class, suggesting the model may be overfit or misaligned with this flow. [DET2, SHAP3]
- *model*: The detector's prediction of 'dos' is not supported by the observed values or the model explanation, and the benign interpretation is consistent with known DNS behavior (KB4, KB5). [DET2, KB4, KB5]

## Alternative explanations

- The observed DNS over UDP connection with conn_state=SF is a normal, expected behavior for DNS queries. Zeek documentation confirms that SF is the standard state for both TCP and UDP DNS connections, and that UDP has no concept of state, so SF reflects a normal establishment and termination. This behavior is consistent with benign service operation. [OBS1, KB4, KB5]

## Limitations

- The detector's conformal set includes 'benign' and 'bruteforce', which introduces ambiguity. Without further evidence of abnormal behavior (e.g., repeated queries, high packet rate, or port scanning), the presence of 'bruteforce' in the conformal set cannot be validated.
- The flow record is a single connection with minimal traffic (duration=0.00254, src_pkts=1, dst_pkts=1), which is typical for DNS queries and does not indicate an attack pattern.
- The model's prediction of 'dos' is not supported by the observed features or the SHAP explanation, which points to benign DNS activity as the primary driver.

## Recommended response

The flow is benign. The observed DNS query with conn_state=SF is standard and expected. The model's prediction of 'dos' is not justified by the data or the SHAP explanation. A human review is recommended to confirm that no other flows in the dataset show anomalous behavior.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r1408596: 13 features; off-benign: none |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted dos, set ['benign', 'bruteforce', 'dos'], scores {'benign': 0.3758, 'bruteforce': 0.06328, 'dos': 0.41, 'probe': 0.03845, 'web': 0.1125} |
| SHAP3 | explain_prediction | C7 | SHAP for benign (raw log-odds): service +1.139, byte_ratio +0.8532, http_status_error +0.5491, dst_port +0.5354, dst_bpp +0.4518 |
| KB4 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB5 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB6 | search_knowledge | C9 | rfc6762-1: RFC 6762: Multicast DNS (Sections 2 and 3) (IETF RFC Editor) <https://www.rfc-editor.org/rfc/rfc6762> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 14/14
- claims flagged by the automatic check: 0/7
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: True
- overall valid: True

## Resources

141.809 s, 6 llm calls, 4 tool calls, 9122 input / 1045 output tokens, 3516.605 J package energy (3222.857 J above idle), peak rss 10208.3 MB
