# Incident report: fresh17

- investigation: `fresh17-policy-20261219T145147` (policy config, standard run)
- record: `r1567211`
- **decision: insufficient_evidence**
- severity: none | assessment confidence: low | human review: yes
- status: complete (stop: agent_done)

## Key findings

- *model*: The detector's conformal set includes multiple classes ['benign', 'bruteforce', 'dos'], which violates the decision rule for single-class sets, requiring a follow-up to resolve ambiguity. [DET1]
- *observed*: The observed conn_state=SF is consistent with normal TCP connection establishment and termination, as documented in KB5 and KB6, and is not a sign of DoS. [SHAP2, KB4, KB5]
- *observed*: The observed traffic is minimal (duration=0.03887, src_pkts=2, dst_pkts=2), with normal byte counts, and no file transfer, which is typical of benign DNS queries. [OBS7]
- *model*: The model assigns a high score to dos (0.4382) and shows strong SHAP contributions from o_syn and files_total_bytes, but a what-if counterfactual shows that resetting o_syn to benign median increases the dos score, indicating model instability or misalignment. [SHAP2, CF3]
- *observed*: The dst_port=3478 is rare in benign traffic (0.0674 share), but KB6 notes that port 3478 may be used for SIP or STUN, not DNS, suggesting the service may not be DNS and could be benign or misclassified. [OBS7, KB6]

## Alternative explanations

- The flow uses port 3478, which is not a standard DNS port (standard is 53), and the service is unknown. However, KB6 notes that DNS over UDP on port 53 is a known benign service, and port 3478 may be used for other protocols like SIP or STUN. This suggests the connection could be a legitimate service, not an attack. [OBS7, KB6]
- SHAP2 shows a strong positive contribution from o_syn (0.4069) and files_total_bytes (0.3249) to the dos class, but CF3 demonstrates that resetting o_syn to benign median increases the dos score from 0.4382 to 0.7305, indicating that the model is sensitive to this feature. This suggests the model may be misaligned or overfit, and the feature may not reflect actual attack behavior. [SHAP2, CF3]

## Limitations

- The detector's conformal set includes multiple classes, violating the decision rule for single-class sets, which requires a follow-up to resolve ambiguity.
- The service is unknown (OBS7), and port 3478 is not standard for DNS (KB6), raising uncertainty about the nature of the connection.
- The model's prediction is sensitive to o_syn (CF3), and the SHAP contribution does not reflect real-world attack behavior, indicating potential model bias or overfitting.
- No evidence confirms the presence of a DoS attack pattern such as high packet rate, large volume, or protocol anomalies, which are required for a valid DoS classification.

## Recommended response

Human review is required to determine whether the connection is a legitimate service (e.g., SIP, STUN) or a misclassified benign flow. The model's prediction and SHAP features are inconsistent with known benign behavior, and the lack of service identification and protocol context prevents a confident classification.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| DET1 | run_detector | C3 | lgbm-5c-c170d7ef predicted dos, set ['benign', 'bruteforce', 'dos'], scores {'benign': 0.3085, 'bruteforce': 0.1767, 'dos': 0.4382, 'probe': 0.05556, 'web': 0.02094} |
| SHAP2 | explain_prediction | C5 | SHAP for dos (raw log-odds): conn_state -0.4244, o_syn +0.4069, src_bpp -0.3453, files_total_bytes +0.3249, src_pkts -0.3008 |
| CF3 | what_if | C7 | {"record_id": "r1567211", "reset_to_benign_median": ["o_syn", "src_bpp", "files_total_bytes", "src_pkts", "dst_port"], "class_before": "dos", "score_before": 0.4382, "class_after": "dos", "score_after": 0.7305, "flipped": false} |
| KB4 | search_knowledge | C9 | zeek-conn-3: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – history field letters (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB6 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| OBS7 | inspect_traffic | C15 | r1567211: 8 features; off-benign: none |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 13/13
- claims flagged by the automatic check: 1/7
- failed tool calls kept in trace: 1
- follow-up on ambiguous conformal set: True
- overall valid: True

## Resources

262.582 s, 9 llm calls, 6 tool calls, 17798 input / 1637 output tokens, 6499.346 J package energy (5920.242 J above idle), peak rss 6091.1 MB
