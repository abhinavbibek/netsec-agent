# Incident report: case14

- investigation: `case14-lean-20261218T214041` (lean config, standard run)
- record: `r0904749`
- **decision: attack**, suspected class **web**
- severity: medium | assessment confidence: medium | human review: yes
- status: complete (stop: agent_done)

## Key findings

- *observed*: The flow exhibits an HTTP status error of 1, which is above the benign p95 (median 0.0), indicating abnormal behavior. [OBS1, SHAP3]
- *model*: The model predicts a web attack with a score of 1.0 for web and negligible scores for benign (2.309e-05) and dos (3.378e-06), placing the predicted class in the web category. [DET2, SHAP3]
- *model*: The SHAP analysis shows that the HTTP status error (value 1) contributes +5.136 to the web attack prediction, which is the strongest feature, followed by files_total_bytes and src_bpp, indicating a high volume of file transfer consistent with web interaction. [SHAP3]
- *knowledge*: The Zeek conn_state=SF indicates a normal TCP connection establishment and termination, which is consistent with benign traffic but may also be part of a web attack like Slowloris, where incomplete requests are sent to exhaust server resources. [OBS1, KB4]
- *knowledge*: KB6 describes Slowloris as an attack that establishes multiple connections and sends incomplete HTTP headers, which matches the observed HTTP status error and high file transfer, suggesting a potential web attack. [KB6]
- *knowledge*: KB5 clarifies that UDP has no concept of state, and DNS over UDP uses port 53, which may explain why a connection with SF state could be benign DNS traffic, but the presence of HTTP status error and port 80 suggests a web service is involved. [KB5]

## Alternative explanations

- The observed conn_state=SF and http_status_error=1 could reflect a benign service such as DNS over UDP, where the connection is established and terminated normally. KB4 explains that SF indicates normal establishment and termination, and KB5 notes that UDP has no state concept, which may be consistent with DNS traffic. This suggests the flow might be a legitimate DNS query rather than a web attack. [OBS1, KB4, KB5]

## Limitations

- The flow uses port 80 and has HTTP status error, which could be part of a legitimate web service, and the presence of conn_state=SF does not rule out benign DNS or other services.
- The model's prediction is based on a single flow, and the SHAP contributions do not confirm the real-world attack technique or intent.
- The benign alternative (e.g., DNS over UDP) is supported by KB4 and KB5, but the HTTP status error and file transfer volume are not typical of DNS traffic, creating a conflict in interpretation.

## Recommended response

The flow shows signs of a web attack, likely related to an incomplete HTTP request (e.g., Slowloris), but the evidence is not definitive due to potential benign service usage. A human review is required to confirm whether the traffic is part of a legitimate service or an actual attack.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r0904749: 13 features; off-benign: http_status_error=1 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted web, set ['web'], scores {'benign': 2.309e-05, 'bruteforce': 2.408e-07, 'dos': 3.378e-06, 'probe': 5.592e-08, 'web': 1.0} |
| SHAP3 | explain_prediction | C7 | SHAP for web (raw log-odds): http_status_error +5.136, files_total_bytes +2.265, src_bpp +0.7539, duration +0.565, conn_state +0.4737 |
| KB4 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB6 | search_knowledge | C9 | imperva-slowloris-1: What is Slowloris? \| Examples & Mitigation Techniques (Imperva Learning Center) <https://www.imperva.com/learn/ddos/slowloris/> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 12/12
- claims flagged by the automatic check: 1/7
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

152.42 s, 6 llm calls, 4 tool calls, 9372 input / 1078 output tokens, 3776.128 J package energy (3303.211 J above idle), peak rss 9623.3 MB
