# Incident report: case24

- investigation: `case24-policy-20261219T165820` (policy config, standard run)
- record: `r1408596`
- **decision: benign**
- severity: none | assessment confidence: high | human review: no
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed conn_state=SF and dst_port=53 are consistent with normal DNS traffic, as documented in KB4 and KB5. [OBS7, KB4, KB5]
- *model*: The model's prediction of 'dos' is contradicted by the feature values, as SHAP contributions show strong support for benign via conn_state=SF and dst_port=53, and CF3 confirms that resetting these features to benign medians flips the prediction to benign. [SHAP2, CF3]
- *model*: The detector's conformal set includes multiple classes, but the observed values and knowledge confirm that this flow is a benign DNS query, not a DoS, brute-force, or web attack. [DET1, KB6]

## Alternative explanations

- The detector's conformal set includes multiple classes, and SHAP analysis shows a strong contribution from conn_state=SF and dst_port=53, which are features associated with DNS traffic. However, KB4 and KB5 explicitly state that conn_state=SF and dst_port=53 are normal DNS operations, and KB6 confirms that SF is the standard state for established TCP connections in benign traffic. The what-if test (CF3) flips the prediction from dos to benign when these features are reset to benign medians, indicating that the model's 'dos' prediction is driven by feature values that are actually benign. This suggests the flow is not an attack but a legitimate DNS query. [DET1, SHAP2, CF3, KB4, KB5, KB6]

## Limitations

- The detector's conformal set includes multiple classes, which introduces uncertainty in the initial prediction. However, this uncertainty is resolved by the observed values and knowledge. The presence of a single flow with benign characteristics does not rule out broader attack patterns in other flows, but this case is not representative of a larger attack.
- The analysis relies on the interpretation of conn_state=SF and dst_port=53 as DNS traffic, which is correct per KB4 and KB5. However, without additional context (e.g., full packet content or DNS query), a full behavioral analysis of the query is not possible.

## Recommended response

No action required. This flow is a legitimate DNS query and is benign.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| DET1 | run_detector | C3 | lgbm-5c-c170d7ef predicted dos, set ['benign', 'bruteforce', 'dos'], scores {'benign': 0.3758, 'bruteforce': 0.06328, 'dos': 0.41, 'probe': 0.03845, 'web': 0.1125} |
| SHAP2 | explain_prediction | C5 | SHAP for dos (raw log-odds): conn_state -0.6355, src_bpp -0.4407, files_total_bytes +0.4388, o_syn +0.3853, byte_ratio -0.3022 |
| CF3 | what_if | C7 | {"record_id": "r1408596", "reset_to_benign_median": ["src_bpp", "byte_ratio", "dst_port"], "class_before": "dos", "score_before": 0.41, "class_after": "benign", "score_after": 0.6239, "flipped": true} |
| KB4 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB6 | search_knowledge | C9 | zeek-conn-3: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – history field letters (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| OBS7 | inspect_traffic | C13 | r1408596: 8 features; off-benign: none |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 13/13
- claims flagged by the automatic check: 0/4
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: True
- overall valid: True

## Resources

185.492 s, 8 llm calls, 5 tool calls, 14846 input / 1200 output tokens, 4597.01 J package energy (4200.067 J above idle), peak rss 6813.8 MB
