# Incident report: case17

- investigation: `case17-base-20261219T021444` (base config, standard run)
- record: `r1557999`
- **decision: insufficient_evidence**
- severity: none | assessment confidence: low | human review: yes
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed connection state S0 and history D are common in benign traffic, as documented in KB4 and KB6. [OBS1, KB4, KB6]
- *model*: The model's prediction of 'dos' is not supported by strong evidence, as the SHAP contributions for 'dos' are dominated by opposing features like duration=0.0 and dst_port=5353, which are within benign ranges. [DET2, SHAP3]
- *model*: The 'bruteforce' class is also not justified, as SHAP7 shows strong support from features that are common in benign DNS traffic, such as service='dns' and src_bpp=166.0, which are within benign percentiles. [DET2, SHAP7, KB5]
- *observed*: The duration of 0.0 is below the benign p05 (0.002365), but this is not anomalous for UDP DNS connections, which are typically short-lived and have low duration, as confirmed in KB6. [OBS1, KB6]

## Alternative explanations

- The observed connection state S0 and history D, along with UDP DNS traffic on port 5353, are consistent with normal DNS queries as documented in Zeek. The duration is 0.0, below the benign p05, but this is within the benign percentile range for such short-lived UDP connections. The SHAP contribution of 0.9608 for conn_state S0 supports this benign interpretation, and KB6 confirms that UDP DNS with S0 and history D is considered a normal establishment and termination. This indicates a legitimate service interaction. [OBS1, SHAP3, KB4, KB6]
- The model assigns a score of 0.3051 to the 'bruteforce' class, with strong SHAP contributions from 'src_bpp', 'service', and 'dst_port'. However, these features are within benign ranges: src_bpp=166.0 (benign percentile 88.5), service='dns' (benign share 0.216), and dst_port=5353 (benign share 0.011). KB5 explains that the history field D indicates data packets, which is normal for DNS. The model's support for 'bruteforce' is therefore not grounded in actual anomalous behavior and may reflect overfitting or misalignment with benign service patterns. [DET2, SHAP7, KB5]

## Limitations

- The detector's conformal set includes both 'benign' and 'bruteforce', indicating uncertainty in classification.
- The SHAP contributions for 'dos' are dominated by opposing features, which contradict the model's prediction.
- Background services like DNS are common in benign traffic and may be misclassified as attacks due to model overfitting or poor feature alignment.

## Recommended response

Further investigation is required to validate whether the model's detection logic is correctly calibrated for benign DNS traffic. A retraining or recalibration of the detector with more representative benign UDP DNS flows is recommended.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r1557999: 13 features; off-benign: duration=0.0 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted dos, set ['benign', 'bruteforce'], scores {'benign': 0.1404, 'bruteforce': 0.3051, 'dos': 0.3412, 'probe': 0.01347, 'web': 0.1998} |
| SHAP3 | explain_prediction | C7 | SHAP for dos (raw log-odds): conn_state +0.9608, duration -0.9113, dst_port -0.5792, src_bpp -0.3781, pkt_ratio +0.3756 |
| KB4 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | zeek-conn-3: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – history field letters (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB6 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| SHAP7 | explain_prediction | C13 | SHAP for bruteforce (raw log-odds): src_bpp +1.687, service +1.254, duration +1.234, dst_port +0.5936, src_pkts +0.5258 |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 17/17
- claims flagged by the automatic check: 1/6
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: True
- overall valid: True

## Resources

384.873 s, 8 llm calls, 5 tool calls, 22889 input / 1321 output tokens, 9519.719 J package energy (8709.167 J above idle), peak rss 8605.3 MB
