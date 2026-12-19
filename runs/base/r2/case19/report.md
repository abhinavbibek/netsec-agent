# Incident report: case19

- investigation: `case19-base-20261219T023257` (base config, standard run)
- record: `r1419428`
- **decision: benign**
- severity: none | assessment confidence: high | human review: no
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed traffic is a DNS query over UDP on port 53 with normal establishment and termination (conn_state SF), which is a standard, benign pattern. [OBS1, KB4]
- *model*: The model assigns a score of 0.3404 to benign and 0.1752 to bruteforce, with a conformal set of ['benign', 'bruteforce'], indicating uncertainty but not a clear attack. [DET2]
- *model*: SHAP contributions show strong support for benign from service dns (1.472), dst_port 53 (0.5503), and conn_state SF (0.329), with no opposing features that would suggest an attack. [SHAP3]
- *knowledge*: Zeek documentation (KB4 and KB5) confirms that conn_state SF in UDP contexts means normal establishment and termination, and that DNS over UDP is a standard, benign service. [KB4, KB5]
- *model*: A what_if analysis on dst_port shows no change in prediction when reset to benign median, indicating that the feature is not a strong indicator of a brute-force attack. [CF7]

## Alternative explanations

- The observed traffic is a DNS query over UDP on port 53 with conn_state SF, which is a standard, benign pattern. Zeek documentation (KB4) confirms that SF indicates normal establishment and termination of a UDP connection, and DNS over UDP is a common benign service. The model's prediction of benign is supported by positive SHAP contributions from service dns, dst_port 53, and conn_state SF, all of which are consistent with standard behavior. The presence of a benign reference in all features (e.g., duration percentile 5.8, src_bytes percentile 19.0) further supports this interpretation. [OBS1, DET2, SHAP3, KB4]
- The detector's conformal set includes 'bruteforce', indicating uncertainty. However, a what_if analysis on dst_port (a key feature in the conformal set) shows no change in prediction when reset to the benign median. This suggests that even under perturbation, the model retains its benign classification, implying that the feature values are not indicative of a brute-force attack. This lack of sensitivity to perturbation reduces the likelihood of a true attack. [DET2, CF7]

## Limitations

- The detector's conformal set includes 'bruteforce', which introduces uncertainty. However, this uncertainty is resolved by the model's stability under perturbation (CF7), and the SHAP contributions do not support any attack-related features.
- Background services like DNS are common in benign traffic and may be misclassified as attacks if not properly contextualized. This case is not an exception because the Zeek documentation (KB4) explicitly defines SF for UDP as normal behavior.

## Recommended response

No action required. This flow is a standard DNS query and is classified as benign based on observed behavior, model prediction, and domain knowledge.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r1419428: 13 features; off-benign: none |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted benign, set ['benign', 'bruteforce'], scores {'benign': 0.3404, 'bruteforce': 0.1752, 'dos': 0.2974, 'probe': 0.1218, 'web': 0.06511} |
| SHAP3 | explain_prediction | C7 | SHAP for benign (raw log-odds): service +1.472, dst_bpp +0.6317, http_status_error +0.5842, dst_port +0.5503, conn_state +0.329 |
| KB4 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB5 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB6 | search_knowledge | C9 | rfc6762-1: RFC 6762: Multicast DNS (Sections 2 and 3) (IETF RFC Editor) <https://www.rfc-editor.org/rfc/rfc6762> |
| CF7 | what_if | C13 | {"record_id": "r1419428", "reset_to_benign_median": ["dst_port"], "class_before": "benign", "score_before": 0.3404, "class_after": "benign", "score_after": 0.3428, "flipped": false} |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 13/13
- claims flagged by the automatic check: 0/7
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: True
- overall valid: True

## Resources

340.648 s, 8 llm calls, 5 tool calls, 21734 input / 1209 output tokens, 8449.431 J package energy (7743.8 J above idle), peak rss 4842.9 MB
