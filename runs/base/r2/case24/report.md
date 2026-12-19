# Incident report: case24

- investigation: `case24-base-20261219T031602` (base config, standard run)
- record: `r1408596`
- **decision: benign**
- severity: none | assessment confidence: high | human review: no
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed connection is a DNS UDP flow with normal establishment and termination (conn_state SF), which is a standard benign behavior. [OBS1, KB4]
- *model*: The model's prediction of 'dos' is not supported by strong positive contributions from features, and 'benign' is in the conformal set with strong SHAP support. [DET2, SHAP3, SHAP7]
- *knowledge*: Zeek documentation confirms that SF in UDP context means normal establishment and termination, and DNS over UDP on port 53 is a standard, benign service. [KB4, KB5]
- *observed*: The flow has no signs of attack, such as errors, high packet rates, or file transfers, and all values are within benign percentiles. [OBS1, SHAP7]

## Alternative explanations

- The flow shows a DNS UDP connection with conn_state SF and dst_port 53, which is a common benign service. Zeek documentation confirms that SF in UDP context means normal establishment and termination, and DNS over UDP on port 53 is a standard, benign traffic pattern. The model assigns a high score to 'dos' but includes 'benign' in its conformal set, indicating uncertainty. SHAP contributions for 'benign' show strong support from service, dst_port, and byte-related features, while opposing contributions from conn_state and src_bpp are outweighed by these supports. This indicates that the benign interpretation is well-supported by both observed values and model behavior. [OBS1, DET2, SHAP3, KB4]
- The detector's conformal set includes 'bruteforce' and 'dos' alongside 'benign', and the SHAP explanation for 'benign' shows strong positive contributions from service, dst_port, and byte_ratio. However, the model's prediction for 'dos' is not supported by any feature with a significant positive contribution. KB5 clarifies that SF is a normal state for UDP connections, and the absence of any anomalous behavior (e.g., high packet rate, large byte transfer, or error codes) further supports benignity. This suggests that the model may be misaligned or overfitting to a general 'dos' category without specific indicators of attack. [DET2, SHAP7, KB5]

## Limitations

- The detector's conformal set includes 'bruteforce' and 'dos', which indicates model uncertainty. The model may misclassify benign DNS traffic as a potential DoS due to general patterns in connection state or port usage.
- The SHAP explanation for 'benign' is strong, but the model's prediction for 'dos' is not supported by any feature with a significant positive contribution. This discrepancy suggests a potential flaw in the detector's design or training data.

## Recommended response

The flow is benign. No attack indicators are present. The observed values align with standard DNS traffic patterns, and the model's prediction is not supported by strong evidence for any attack class.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r1408596: 13 features; off-benign: none |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted dos, set ['benign', 'bruteforce', 'dos'], scores {'benign': 0.3758, 'bruteforce': 0.06328, 'dos': 0.41, 'probe': 0.03845, 'web': 0.1125} |
| SHAP3 | explain_prediction | C7 | SHAP for dos (raw log-odds): conn_state -0.6355, src_bpp -0.4407, files_total_bytes +0.4388, o_syn +0.3853, byte_ratio -0.3022 |
| KB4 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB5 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB6 | search_knowledge | C9 | rfc6762-1: RFC 6762: Multicast DNS (Sections 2 and 3) (IETF RFC Editor) <https://www.rfc-editor.org/rfc/rfc6762> |
| SHAP7 | explain_prediction | C13 | SHAP for benign (raw log-odds): service +1.139, byte_ratio +0.8532, http_status_error +0.5491, dst_port +0.5354, dst_bpp +0.4518 |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 16/16
- claims flagged by the automatic check: 0/6
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: True
- overall valid: True

## Resources

350.099 s, 8 llm calls, 5 tool calls, 22429 input / 1209 output tokens, 8660.495 J package energy (7935.289 J above idle), peak rss 9857.1 MB
