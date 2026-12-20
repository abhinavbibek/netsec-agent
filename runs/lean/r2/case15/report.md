# Incident report: case15

- investigation: `case15-lean-20261219T020418` (lean config, standard run)
- record: `r0705627`
- **decision: attack**, suspected class **web**
- severity: medium | assessment confidence: medium | human review: yes
- status: complete (stop: agent_done)

## Key findings

- *observed*: The flow exhibits an HTTP status error of 1, which is above the benign p95 (median 0.0), indicating abnormal behavior in a web service interaction. [OBS1, SHAP3]
- *model*: The model predicts the class as 'web' with a score of 1.0, and the benign score is 2.757e-07, indicating strong confidence in a web attack classification. [DET2, SHAP3]
- *model*: The SHAP analysis shows that the HTTP status error (value 1) contributes +5.011 log-odds, which is the dominant feature driving the prediction of a web attack. [SHAP3]
- *knowledge*: The Zeek conn_state=SF indicates a normal TCP connection establishment and termination, which is consistent with benign behavior, but combined with an HTTP status error, it may reflect a malformed or incomplete request, as seen in Slowloris attacks (KB6). [OBS1, KB4, KB6]
- *knowledge*: The presence of a DNS connection (KB5) and an HTTP service (OBS1) suggests a legitimate client-server interaction, which could be benign, but the HTTP status error may indicate a failure in service handling, possibly due to an attack. [OBS1, KB5]

## Alternative explanations

- The observed conn_state=SF and http_status_error=1 are consistent with a normal TCP connection (SF) and a DNS query (KB5), where HTTP status errors may arise due to DNS resolution or client-side misbehavior. This suggests a benign service interaction, such as a client retrieving a resource via HTTP over DNS, rather than an attack. [OBS1, KB4, KB5]

## Limitations

- The HTTP status error may arise from benign client behavior or DNS resolution, not necessarily an attack.
- The model's prediction is based on a single flow and does not confirm the attack's intent or impact.
- No packet-level analysis or payload inspection is available to confirm whether the request was malformed or part of a known attack pattern.

## Recommended response

Initiate a deeper inspection of the client-side behavior and the full HTTP request stream to confirm whether the status error is due to a legitimate client error or an attack. Monitor for repeated occurrences of similar flows to assess attack patterns.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r0705627: 13 features; off-benign: http_status_error=1 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted web, set ['web'], scores {'benign': 2.757e-07, 'bruteforce': 4.052e-09, 'dos': 1.585e-07, 'probe': 7.922e-09, 'web': 1.0} |
| SHAP3 | explain_prediction | C7 | SHAP for web (raw log-odds): http_status_error +5.011, files_total_bytes +2.137, src_bpp +1.147, byte_ratio +0.94, duration +0.8098 |
| KB4 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB6 | search_knowledge | C9 | imperva-slowloris-1: What is Slowloris? \| Examples & Mitigation Techniques (Imperva Learning Center) <https://www.imperva.com/learn/ddos/slowloris/> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 13/13
- claims flagged by the automatic check: 0/6
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

135.777 s, 6 llm calls, 4 tool calls, 9371 input / 954 output tokens, 3367.091 J package energy (3081.141 J above idle), peak rss 7032.0 MB
