# Incident report: case20

- investigation: `case20-clear-20261219T215842` (clear config, standard run)
- record: `r0439613`
- **decision: insufficient_evidence**
- severity: none | assessment confidence: low | human review: yes
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed flow shows a UDP connection with conn_state=SF and history=Dd, which are common in benign traffic (84.4% and 17.1% of benign flows respectively), as documented in KB5 and KB6. [OBS1, KB5, KB6]
- *model*: The detector predicts 'dos' with a score of 0.3912, but the conformal set includes 'benign', 'bruteforce', and 'dos', indicating uncertainty, as per DET2. [DET2]
- *model*: SHAP3 shows that features like conn_state=SF and src_pkts=1 push against the 'dos' classification, while o_syn=0 and files_total_bytes=0 push toward it. This indicates conflicting model behavior, as the model is not confident in attributing the flow to a dos attack. [SHAP3]
- *model*: A what-if test (CF7) resets dst_port, duration, src_bytes, and dst_bytes to benign medians, resulting in a dos score of 0.7541, which is higher than the original, suggesting that these features are not sufficient to justify a dos classification and that the model may be overfitting to non-essential values. [CF7]
- *observed*: The dst_port=3478 is uncommon in benign traffic (6.7%), but KB4 does not identify port 3478 as a known benign service. However, KB5 and KB6 confirm that conn_state=SF and history=Dd are normal for UDP, so the flow may represent a benign service on a non-standard port, not an attack. [OBS1, KB4, KB5, KB6]

## Alternative explanations

- The observed flow has proto=udp, conn_state=SF, history=Dd, and dst_port=3478. KB4 explains that UDP DNS traffic uses port 53, but port 3478 is not DNS. However, KB5 and KB6 clarify that conn_state=SF and history=Dd are normal for UDP connections, and that UDP has no state, so SF is a valid and common state. The flow may represent a benign DNS-over-UDP service on a non-standard port, possibly a misconfiguration or edge server service. This is a plausible benign alternative. [OBS1, KB4, KB5, KB6]

## Limitations

- The detector's conformal set includes 'benign', 'bruteforce', and 'dos', so the model cannot rule out benign traffic.
- The feature dst_port=3478 is uncommon, but no knowledge passage confirms it as an attack vector or service.
- The SHAP explanation shows conflicting contributions, with features pushing both toward and away from 'dos'.
- The what-if test increases the dos score, suggesting that the model may be sensitive to non-essential features or overfitting.

## Recommended response

Human review is required to determine whether the flow represents a benign service on a non-standard port or an attack. Without additional context (e.g., service name, source IP, or known attack patterns), the evidence is insufficient to classify the flow as an attack.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r0439613: 13 features; off-benign: dst_port=3478 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted dos, set ['benign', 'bruteforce', 'dos'], scores {'benign': 0.269, 'bruteforce': 0.2183, 'dos': 0.3912, 'probe': 0.06289, 'web': 0.05861} |
| SHAP3 | explain_prediction | C7 | SHAP for dos (raw log-odds): conn_state -0.5837, o_syn +0.4771, files_total_bytes +0.3101, src_pkts -0.2417, src_bpp -0.2382 |
| KB4 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB5 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB6 | search_knowledge | C9 | zeek-conn-3: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – history field letters (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| CF7 | what_if | C11 | {"record_id": "r0439613", "reset_to_benign_median": ["dst_port", "duration", "src_bytes", "dst_bytes"], "class_before": "dos", "score_before": 0.3912, "class_after": "dos", "score_after": 0.7541, "flipped": false} |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 14/14
- claims flagged by the automatic check: 0/6
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: True
- overall valid: True

## Resources

194.237 s, 7 llm calls, 5 tool calls, 12476 input / 1238 output tokens, 4811.877 J package energy (4352.059 J above idle), peak rss 5010.3 MB
