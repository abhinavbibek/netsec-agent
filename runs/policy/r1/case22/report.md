# Incident report: case22

- investigation: `case22-policy-20261219T165129` (policy config, standard run)
- record: `r1587983`
- **decision: benign**
- severity: none | assessment confidence: low | human review: yes
- status: complete (stop: agent_done)

## Key findings

- *model*: The model predicts benign with a score of 0.5684, and the conformal set includes both benign and dos, indicating uncertainty. [DET1]
- *model*: SHAP analysis shows that conn_state=SF (+1.621), duration=0.002871 (+0.8074), and dst_port=80 (+0.4772) support the benign classification. [SHAP2]
- *model*: A what-if test resetting duration and dst_port to benign median values flips the prediction to dos (dos 0.8122), indicating that these features are critical and that the model is sensitive to small changes. [CF3]
- *observed*: The observed values—conn_state=SF, duration=0.002871, dst_port=80—are within benign ranges and consistent with normal traffic. [OBS7]
- *knowledge*: KB4 confirms that conn_state=SF is normal for established connections, such as DNS, which is a benign service. [KB4]
- *knowledge*: KB5 explains that UDP DNS connections use conn_state=SF, which is benign and not indicative of an attack. [KB5]
- *knowledge*: KB6 provides context that conn_state=SF is the same as S1 and indicates normal establishment and termination, which is consistent with benign traffic. [KB6]

## Alternative explanations

- The model predicts benign with a score of 0.5684, and the SHAP contributions show that features such as conn_state=SF (+1.621), duration=0.002871 (+0.8074), and dst_port=80 (+0.4772) support the benign classification. A what-if test resetting duration and dst_port to benign median values flips the prediction to dos (dos 0.8122), indicating that these features are critical. However, the observed values are within benign ranges, and KB4 confirms that conn_state=SF is normal for established connections like DNS, which is benign. This suggests the flow is not an attack. [DET1, SHAP2, CF3, OBS7]
- The conformal set ['benign', 'dos'] includes two classes, and the model's prediction is not confident. The what-if test shows that changing duration and dst_port to median values flips the prediction to dos, indicating model instability. This suggests that the flow may be misclassified, and the observed values (e.g., duration=0.002871, dst_port=80) are not sufficient to rule out a DoS attack. However, no actual attack behavior (e.g., RST, SYN flood) is observed, and KB5 notes that UDP DNS connections use SF state, which is benign. Thus, the flow may represent a benign service, such as DNS over UDP, rather than an attack. [DET1, CF3, OBS7]

## Limitations

- The conformal set includes both benign and dos, indicating model uncertainty. The what-if test shows that small changes in duration and dst_port can flip the prediction, suggesting the model is sensitive to these features and may not generalize well.
- The flow has a very short duration (0.002871 seconds), which is atypical for normal service usage and may be a sign of a probing or DoS attempt. However, no RST or SYN flood is observed, and the connection state is normal.
- Background services such as DNS (port 80) are common in benign traffic, and the observed values do not contradict a benign origin. However, the model's low confidence and sensitivity to feature changes require human review to rule out a subtle attack.

## Recommended response

The flow appears to be a benign DNS connection with normal establishment and termination (conn_state=SF). The model's uncertainty and sensitivity to duration and port values suggest a need for human review to confirm that no underlying attack is occurring. No attack indicators (e.g., RST, SYN flood) are present, and the observed values align with known benign service behavior.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| DET1 | run_detector | C3 | lgbm-5c-c170d7ef predicted benign, set ['benign', 'dos'], scores {'benign': 0.5684, 'bruteforce': 0.0005706, 'dos': 0.4298, 'probe': 0.0003143, 'web': 0.0008658} |
| SHAP2 | explain_prediction | C5 | SHAP for benign (raw log-odds): conn_state +1.621, o_fin +0.9128, duration +0.8074, dst_port +0.4772, src_pkts +0.3719 |
| CF3 | what_if | C7 | {"record_id": "r1587983", "reset_to_benign_median": ["duration", "dst_port"], "class_before": "benign", "score_before": 0.5684, "class_after": "dos", "score_after": 0.8122, "flipped": true} |
| KB4 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB6 | search_knowledge | C9 | zeek-conn-2: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 2) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| OBS7 | inspect_traffic | C13 | r1587983: 8 features; off-benign: none |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 14/14
- claims flagged by the automatic check: 0/9
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: True
- overall valid: True

## Resources

244.411 s, 8 llm calls, 5 tool calls, 14658 input / 1644 output tokens, 6050.87 J package energy (5527.845 J above idle), peak rss 5961.6 MB
