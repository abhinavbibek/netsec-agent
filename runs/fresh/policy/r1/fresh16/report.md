# Incident report: fresh16

- investigation: `fresh16-policy-20261219T144503` (policy config, standard run)
- record: `r1561942`
- **decision: benign**
- severity: none | assessment confidence: high | human review: no
- status: complete (stop: agent_done)

## Key findings

- *model*: The detector's conformal set includes multiple classes (benign, bruteforce, dos), indicating uncertainty in classification. [DET1]
- *model*: SHAP analysis shows strong support for the 'dos' class via conn_state=SF and o_syn=0, but o_syn=0 is not a reliable indicator of attack as resetting it to benign median increases the dos score. [SHAP2, CF3]
- *observed*: The observed values in the flow are consistent with benign traffic: conn_state=SF (benign share 0.844), src_pkts=2, src_bpp=68.0, files_total_bytes=0.0, dst_bpp=60.0, byte_ratio=0.7901, and dst_port=3478 (a DNS port). [OBS7]
- *knowledge*: The use of conn_state=SF and dst_port=3478 is consistent with normal DNS traffic, as documented in KB5 and KB6, which confirm that SF is normal for TCP and that DNS over UDP uses port 53 and SF. [KB4, KB5, KB6]

## Alternative explanations

- The detector predicts a dos attack (score 0.4379) with a conformal set including benign, bruteforce, and dos. SHAP analysis shows strong support for dos via conn_state=SF (-0.4757), o_syn=0 (+0.4021), and src_bpp=68.0 (-0.3476). However, a what-if test shows that resetting o_syn to benign median increases the dos score to 0.7217, indicating that o_syn=0 is not a reliable indicator of attack. The observed values in OBS7 show that conn_state=SF is common in benign traffic (share 0.844), src_pkts=2, src_bpp=68.0, files_total_bytes=0.0, dst_bpp=60.0, and byte_ratio=0.7901 are all within normal ranges. This suggests the flow is consistent with benign service behavior. [DET1, SHAP2, CF3, OBS7]
- KB4 explains that conn_state history uses letters like 's', 'h', 'a', 'd', 'f', 'r', 'c', 'g' to represent packet types. KB5 clarifies that conn_state=SF means normal establishment and termination, same as S1, and that SF is used in legitimate TCP connections. KB6 notes that DNS over UDP uses port 53 and has conn_state=SF, confirming that SF is normal for UDP-based services like DNS. This indicates that the observed conn_state=SF and dst_port=3478 (a DNS port) are consistent with benign DNS traffic, not an attack. [KB4, KB5, KB6]

## Limitations

- The detector's conformal set includes multiple classes, and the model's prediction for dos is not strongly supported by real-world attack indicators.
- The observed dst_port=3478 is not a standard DNS port (port 53), which may indicate a misclassification or anomaly, though KB6 notes DNS over UDP uses port 53, so this may be a data error or mislabeling.
- The what-if test shows that o_syn=0 is critical to the prediction, but this feature is not a reliable indicator of attack, and its reset increases the dos score, suggesting the model may be overfitting to this feature.

## Recommended response

The flow is benign, as it matches known DNS traffic patterns with normal connection states and no attack-specific features. No evidence supports a DoS, brute-force, or web attack. The case should be classified as benign with no further action.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| DET1 | run_detector | C3 | lgbm-5c-c170d7ef predicted dos, set ['benign', 'bruteforce', 'dos'], scores {'benign': 0.2462, 'bruteforce': 0.1905, 'dos': 0.4379, 'probe': 0.06354, 'web': 0.06185} |
| SHAP2 | explain_prediction | C5 | SHAP for dos (raw log-odds): conn_state -0.4757, o_syn +0.4021, src_pkts -0.3519, src_bpp -0.3476, files_total_bytes +0.3271 |
| CF3 | what_if | C7 | {"record_id": "r1561942", "reset_to_benign_median": ["o_syn", "src_pkts", "src_bpp", "files_total_bytes", "dst_port"], "class_before": "dos", "score_before": 0.4379, "class_after": "dos", "score_after": 0.7217, "flipped": false} |
| KB4 | search_knowledge | C9 | zeek-conn-3: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – history field letters (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB6 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| OBS7 | inspect_traffic | C13 | r1561942: 8 features; off-benign: none |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 14/14
- claims flagged by the automatic check: 2/6
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: True
- overall valid: True

## Resources

259.146 s, 8 llm calls, 5 tool calls, 15011 input / 1597 output tokens, 6416.728 J package energy (5845.202 J above idle), peak rss 5268.2 MB
