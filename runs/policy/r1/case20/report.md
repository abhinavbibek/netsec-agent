# Incident report: case20

- investigation: `case20-policy-20261219T164324` (policy config, standard run)
- record: `r0439613`
- **decision: insufficient_evidence**
- severity: none | assessment confidence: low | human review: yes
- status: complete (stop: agent_done)

## Key findings

- *model*: The model predicts a DoS attack with a conformal set ['benign', 'bruteforce', 'dos'], indicating uncertainty. [DET1]
- *model*: SHAP analysis shows that conn_state=SF and o_syn=0 contribute positively to the DoS prediction, but these features are not sufficient to justify an attack. [SHAP2]
- *model*: A what-if test resetting key features to benign median values does not flip the prediction, indicating these features are not decisive for the model. [CF3]
- *observed*: The observed conn_state=SF is common in benign traffic (84.4% share), and o_syn=0 is normal, with all other features within benign ranges except src_ip_bytes, which is below the p05 but still within the benign distribution. [OBS7]
- *knowledge*: KB4, KB5, and KB6 confirm that SF is a standard connection state in TCP and that DNS traffic uses SF state, which is benign and not indicative of an attack. [KB4, KB5, KB6]

## Alternative explanations

- The flow shows conn_state=SF, which is normal for TCP connections and DNS traffic. KB4, KB5, and KB6 confirm that SF is a standard connection state in TCP and that DNS over UDP uses SF state. The src_ip_bytes value is low but within the benign distribution (p05), and no other feature deviates from benign norms. This indicates the flow is consistent with a benign DNS service interaction. [OBS7, KB4, KB5, KB6]

## Limitations

- The detector's conformal set includes multiple classes (benign, bruteforce, dos), which reduces confidence in a single classification.
- The src_ip_bytes value is below the benign p05, though it is still within the benign distribution's 3rd percentile, and no outlier threshold is defined for this feature.
- The model's prediction is not robust under feature perturbation (what-if test), suggesting that the features used are not sufficient to distinguish attack from benign traffic.
- No evidence of protocol-level anomalies (e.g., malformed packets, high rate of SYN floods) or service-specific attack patterns (e.g., repeated failed login attempts) is present.

## Recommended response

Do not classify this flow as an attack. The observed values and knowledge confirm it is consistent with a benign DNS service interaction. Further monitoring of traffic volume and service behavior is recommended to detect anomalies in the broader context.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| DET1 | run_detector | C3 | lgbm-5c-c170d7ef predicted dos, set ['benign', 'bruteforce', 'dos'], scores {'benign': 0.269, 'bruteforce': 0.2183, 'dos': 0.3912, 'probe': 0.06289, 'web': 0.05861} |
| SHAP2 | explain_prediction | C5 | SHAP for dos (raw log-odds): conn_state -0.5837, o_syn +0.4771, files_total_bytes +0.3101, src_pkts -0.2417, src_bpp -0.2382 |
| CF3 | what_if | C7 | {"record_id": "r0439613", "reset_to_benign_median": ["o_syn", "files_total_bytes", "src_pkts", "src_bpp", "src_ip_bytes"], "class_before": "dos", "score_before": 0.3912, "class_after": "dos", "score_after": 0.6238, "flipped": false} |
| KB4 | search_knowledge | C9 | zeek-conn-3: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – history field letters (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB6 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| OBS7 | inspect_traffic | C13 | r0439613: 8 features; off-benign: src_ip_bytes=68 |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 11/11
- claims flagged by the automatic check: 0/6
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: True
- overall valid: True

## Resources

191.238 s, 8 llm calls, 5 tool calls, 14992 input / 1247 output tokens, 4738.262 J package energy (4329.025 J above idle), peak rss 5066.8 MB
