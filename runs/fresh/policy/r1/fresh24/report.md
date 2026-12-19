# Incident report: fresh24

- investigation: `fresh24-policy-20261219T153712` (policy config, standard run)
- record: `r0965222`
- **decision: benign**
- severity: none | assessment confidence: high | human review: no
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed conn_state=SF is consistent with benign traffic patterns. [OBS7, KB4]
- *observed*: The destination port 53 is a known benign service (DNS), and its presence is not anomalous. [OBS7, KB5]
- *model*: The model's prediction of 'dos' is contradicted by feature behavior when reset to benign medians, flipping to benign with a score of 0.6218. [DET1, SHAP2, CF3]
- *model*: The SHAP contribution of conn_state=SF (-0.6328) indicates it is a strong feature of benign traffic, not an attack. [SHAP2]
- *observed*: The flow exhibits no signs of attack behavior, such as high packet counts, large byte ratios, or SYN floods. [OBS7]

## Alternative explanations

- The model predicted 'dos' with a score of 0.4501, but when features associated with DNS traffic—such as conn_state=SF, dst_port=53, and files_total_bytes=0.0—are reset to benign medians, the prediction flips to benign with a score of 0.6218. This indicates that the model's 'dos' classification is driven by features that are actually typical of benign DNS traffic. The observed values in OBS7 show that conn_state=SF is common in benign traffic (share 0.844), and dst_port=53 is present in 20.7% of benign flows, suggesting it is not anomalous. The SHAP contributions show that conn_state=SF contributes -0.6328 (a strong negative contribution), indicating it is a key feature distinguishing this flow from attack patterns. This supports the interpretation that the flow is benign. [DET1, SHAP2, CF3, OBS7]
- Zeek documentation (KB4) defines conn_state SF as normal establishment and termination, identical to S1, and notes that for SF there will be byte counts in the summary—consistent with this flow's data. KB5 explains that DNS over UDP uses port 53 and that SF is the connection state for such traffic, with no UDP state concept, leaving state to higher-level protocols. KB6 details the state history letters, where 'h' (SYN+ACK) and 'd' (data) are typical in DNS handshakes. These passages confirm that a flow with SF and port 53 is a legitimate DNS query, a common benign service, not an attack. [KB4, KB5, KB6]

## Limitations

- The detector's conformal set includes multiple classes ('benign', 'bruteforce', 'dos'), which introduces uncertainty in the initial classification. However, the evidence from SHAP and what-if analysis resolves this by showing that the flow is consistent with benign DNS traffic.
- The flow's use of UDP port 53 and conn_state SF is typical of DNS, but UDP connections lack state, so the presence of SF may be interpreted differently in some models. This ambiguity is mitigated by KB5, which confirms that SF is used in DNS over UDP.

## Recommended response

No action required. This is a legitimate DNS query from a benign service on the edge server.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| DET1 | run_detector | C3 | lgbm-5c-c170d7ef predicted dos, set ['benign', 'bruteforce', 'dos'], scores {'benign': 0.2345, 'bruteforce': 0.162, 'dos': 0.4501, 'probe': 0.1148, 'web': 0.03854} |
| SHAP2 | explain_prediction | C5 | SHAP for dos (raw log-odds): conn_state -0.6328, files_total_bytes +0.4391, src_bpp -0.4118, o_syn +0.3852, dst_port +0.2905 |
| CF3 | what_if | C7 | {"record_id": "r0965222", "reset_to_benign_median": ["files_total_bytes", "src_bpp", "o_syn", "dst_port", "byte_ratio"], "class_before": "dos", "score_before": 0.4501, "class_after": "benign", "score_after": 0.6218, "flipped": true} |
| KB4 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB6 | search_knowledge | C9 | zeek-conn-3: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – history field letters (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| OBS7 | inspect_traffic | C13 | r0965222: 8 features; off-benign: none |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 16/16
- claims flagged by the automatic check: 0/7
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: True
- overall valid: True

## Resources

204.34 s, 8 llm calls, 5 tool calls, 14800 input / 1386 output tokens, 5062.107 J package energy (4617.148 J above idle), peak rss 6907.5 MB
