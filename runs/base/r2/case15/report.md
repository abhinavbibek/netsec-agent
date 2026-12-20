# Incident report: case15

- investigation: `case15-base-20261219T015937` (base config, standard run)
- record: `r0705627`
- **decision: attack**, suspected class **web**
- severity: medium | assessment confidence: medium | human review: no
- status: complete (stop: agent_done)

## Key findings

- *observed*: The flow exhibits an http_status_error value of 1, which is above the benign p95 (100%) and is not observed in benign traffic. [OBS1, SHAP3, KB4]
- *model*: The model predicts the class as 'web' with a raw score of 7.879 and a contribution of 5.011 from http_status_error, indicating strong support for the web attack class. [DET2, SHAP3]
- *knowledge*: The conn_state value 'SF' is consistent with normal, benign HTTP connections as defined in Zeek documentation. [OBS1, KB5]
- *observed*: The duration (0.155 seconds) is within the benign percentile range (24.1%), indicating it is not unusually short for benign traffic. [OBS1]
- *knowledge*: The presence of http_status_error=1 in a TCP HTTP flow is a known indicator of web attacks such as Slowloris, as described in Imperva's documentation. [KB4]
- *knowledge*: Background services like DNS (mDNS on port 5353) are common in benign traffic and may be present in this flow, suggesting a benign origin. [KB6]

## Alternative explanations

- The observed http_status_error=1 and short duration (0.155 seconds) are consistent with a web attack like Slowloris, where incomplete HTTP requests are sent to exhaust server resources. However, Zeek's conn_state value 'SF' indicates normal establishment and termination, which is typical of benign HTTP traffic. The benign share for http_status_error is 100%, meaning such errors are rare in normal traffic, suggesting this is an outlier. This supports the possibility of a web attack but does not rule out benign service anomalies. [OBS1, KB4, KB5]
- The conn_state 'SF' is explicitly defined in Zeek documentation as normal establishment and termination, which is expected in benign HTTP traffic. The presence of a DNS-like query (mDNS) on port 5353 is not directly linked to the observed flow, and no evidence connects this to the flow's service or port. This suggests that background services may be present, and the flow could represent a benign service interaction rather than an attack. [OBS1, KB5, KB6]

## Limitations

- The model's prediction is based on a single flow and does not confirm the attack's intent or impact. The http_status_error=1 is rare in benign traffic, but its presence alone does not prove an attack without additional context.
- The flow's duration and packet counts are within benign percentiles, which weakens the case for a DoS or probing attack. Background services like mDNS may explain the presence of HTTP traffic without malicious intent.

## Recommended response

Monitor for repeated occurrences of http_status_error=1 in HTTP flows, especially with short durations. Investigate if this is part of a broader attack pattern or a benign service anomaly. Consider validating with additional traffic or logs from the edge server.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r0705627: 13 features; off-benign: http_status_error=1 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted web, set ['web'], scores {'benign': 2.757e-07, 'bruteforce': 4.052e-09, 'dos': 1.585e-07, 'probe': 7.922e-09, 'web': 1.0} |
| SHAP3 | explain_prediction | C7 | SHAP for web (raw log-odds): http_status_error +5.011, files_total_bytes +2.137, src_bpp +1.147, byte_ratio +0.94, duration +0.8098 |
| KB4 | search_knowledge | C9 | imperva-slowloris-1: What is Slowloris? \| Examples & Mitigation Techniques (Imperva Learning Center) <https://www.imperva.com/learn/ddos/slowloris/> |
| KB5 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB6 | search_knowledge | C9 | rfc6762-1: RFC 6762: Multicast DNS (Sections 2 and 3) (IETF RFC Editor) <https://www.rfc-editor.org/rfc/rfc6762> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 16/16
- claims flagged by the automatic check: 0/8
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

279.283 s, 6 llm calls, 4 tool calls, 14407 input / 1120 output tokens, 6912.323 J package energy (6324.146 J above idle), peak rss 6667.0 MB
