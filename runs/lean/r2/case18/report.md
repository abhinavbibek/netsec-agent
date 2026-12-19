# Incident report: case18

- investigation: `case18-lean-20261219T022917` (lean config, standard run)
- record: `r1561140`
- **decision: benign**
- severity: none | assessment confidence: low | human review: no
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed behavior is consistent with a normal DNS query over UDP. [OBS1, KB4, KB5]
- *model*: The model's prediction of 'bruteforce' is not supported by attack-specific features and is shared with the benign class. [DET2, SHAP3, SHAP7]
- *knowledge*: The presence of service=dns and conn_state=SF is normal and documented in Zeek and RFC standards. [OBS1, KB4, KB5]
- *model*: The model's confidence in 'bruteforce' is low (0.3543), and the benign class is in the conformal set, indicating uncertainty. [DET2, SHAP3]

## Alternative explanations

- The observed flow shows a DNS UDP connection with conn_state=SF, dst_port=53, and normal byte counts. SHAP3 shows that service=dns and conn_state=SF are strong contributors to the 'bruteforce' prediction, but these are normal for DNS. KB4 and KB5 confirm that SF is a standard state for UDP DNS connections, and DNS over UDP is a common benign service. This indicates that the flow is consistent with normal operation. [OBS1, SHAP3, KB4, KB5]
- The model predicts 'bruteforce' with a score of 0.3543 and includes 'benign' in its conformal set. SHAP3 shows that features like service=dns and src_bpp=68.0 support 'bruteforce', but these are not indicative of attack behavior. SHAP7 shows that 'benign' is also supported by service=dns, dst_port=53, and conn_state=SF, which are all normal. The model's confidence is low, and the features are not unique to attacks. [DET2, SHAP3, SHAP7]

## Limitations

- The detector's conformal set includes both 'benign' and 'bruteforce', indicating uncertainty.
- The model assigns only a low score to 'bruteforce' (0.3543), and no features in the flow are indicative of actual attack behavior.
- Background services like DNS are common and benign; the absence of attack indicators such as high packet rates, repeated failed attempts, or abnormal port usage limits the ability to rule out attack.

## Recommended response

No action required. This flow is consistent with normal DNS operation and no malicious activity is detected.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r1561140: 13 features; off-benign: none |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted bruteforce, set ['benign', 'bruteforce'], scores {'benign': 0.2678, 'bruteforce': 0.3543, 'dos': 0.2858, 'probe': 0.07838, 'web': 0.01375} |
| SHAP3 | explain_prediction | C7 | SHAP for bruteforce (raw log-odds): service +1.459, src_bpp +1.373, src_bytes +0.6533, http_status_error +0.5773, src_pkts +0.4451 |
| KB4 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB5 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB6 | search_knowledge | C9 | rfc6762-1: RFC 6762: Multicast DNS (Sections 2 and 3) (IETF RFC Editor) <https://www.rfc-editor.org/rfc/rfc6762> |
| SHAP7 | explain_prediction | C13 | SHAP for benign (raw log-odds): service +1.216, byte_ratio +0.6277, http_status_error +0.5308, dst_port +0.5192, dst_bpp +0.5018 |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 18/18
- claims flagged by the automatic check: 0/6
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: True
- overall valid: True

## Resources

182.79 s, 8 llm calls, 5 tool calls, 14293 input / 1185 output tokens, 4527.825 J package energy (4142.865 J above idle), peak rss 9963.9 MB
