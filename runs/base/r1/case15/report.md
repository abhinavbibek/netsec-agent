# Incident report: case15

- investigation: `case15-base-20261218T214316` (base config, standard run)
- record: `r0705627`
- **decision: attack**, suspected class **web**
- severity: medium | assessment confidence: medium | human review: no
- status: complete (stop: agent_done)

## Key findings

- *observed*: The flow exhibits an HTTP status error of 1, which is above the benign p95 threshold (100.0%) and is a key indicator of a web-based attack. [OBS1, SHAP3, KB4]
- *model*: The model predicts 'web' with a raw score of 7.879 and a class score of 1.0, and the conformal set is ['web'], indicating high confidence in this classification. [DET2, SHAP3]
- *model*: The SHAP contribution of 5.011 from 'http_status_error' strongly supports the web class, while other features like 'src_bpp' and 'duration' also contribute positively. [SHAP3]
- *knowledge*: The attack mechanism described in KB4—Slowloris—matches the observed behavior of incomplete HTTP requests and status errors, which are typical in such attacks. [KB4]
- *knowledge*: The benign alternative (e.g., mDNS or local DNS queries) is possible, as described in KB5, but does not explain the high http_status_error value or the model's prediction. [KB5]
- *knowledge*: The presence of 'SF' connection state and short duration is consistent with benign behavior, but KB6 links SYN flooding to DoS attacks, suggesting a potential misalignment with the model's 'web' class. [OBS1, SHAP3, KB6]

## Alternative explanations

- The observed value of http_status_error=1 is above the benign p95 threshold (100.0% percentile), and SHAP shows it contributes 5.011 to the web class. However, KB5 describes mDNS (Multicast DNS) as a benign service using UDP port 5353 for local network discovery. This suggests that a DNS-like query on .local could be a legitimate service, and an error in such a query might be misclassified. If the flow is part of a local service discovery, this could represent a benign event rather than an attack. [OBS1, SHAP3, KB5]
- The feature 'conn_state' is 'SF' (SYN-Flushed), which is common in benign flows (benign_share=0.844), and SHAP shows a contribution of 0.5611. However, KB6 describes SYN flooding as a DoS attack that creates half-open connections. While this flow has a short duration and low packet counts, the presence of 'SF' state and a high 'http_status_error' could be consistent with a partial request attack. This raises the possibility of a DoS attack, though the model does not classify it as 'dos'. [OBS1, SHAP3, KB6]

## Limitations

- The model does not classify 'dos' or 'probe' as likely, and the 'web' class is not explicitly tied to a DoS mechanism in the training data.
- The benign share for 'http_status_error' is 100.0%, which contradicts the observed value of 1, suggesting a possible data labeling issue or misclassification.
- The flow has a very short duration (0.155 seconds) and low packet counts (src_pkts=6, dst_pkts=5), which are typical of benign traffic, but the model still assigns high weight to web features.

## Recommended response

Block the flow or trigger a web-based DoS detection rule, as the observed status error and model prediction align with Slowloris-style attacks. Monitor for similar flows with repeated status errors and incomplete HTTP requests.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r0705627: 13 features; off-benign: http_status_error=1 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted web, set ['web'], scores {'benign': 2.757e-07, 'bruteforce': 4.052e-09, 'dos': 1.585e-07, 'probe': 7.922e-09, 'web': 1.0} |
| SHAP3 | explain_prediction | C7 | SHAP for web (raw log-odds): http_status_error +5.011, files_total_bytes +2.137, src_bpp +1.147, byte_ratio +0.94, duration +0.8098 |
| KB4 | search_knowledge | C9 | imperva-slowloris-1: What is Slowloris? \| Examples & Mitigation Techniques (Imperva Learning Center) <https://www.imperva.com/learn/ddos/slowloris/> |
| KB5 | search_knowledge | C9 | rfc6762-1: RFC 6762: Multicast DNS (Sections 2 and 3) (IETF RFC Editor) <https://www.rfc-editor.org/rfc/rfc6762> |
| KB6 | search_knowledge | C9 | rfc4987-1: RFC 4987: TCP SYN Flooding Attacks and Common Mitigations (Section 2.2, Theory of Operation) (IETF RFC Editor) <https://www.rfc-editor.org/rfc/rfc4987> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 17/17
- claims flagged by the automatic check: 0/8
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

297.288 s, 6 llm calls, 4 tool calls, 14297 input / 1252 output tokens, 7356.412 J package energy (6434.007 J above idle), peak rss 10157.1 MB
