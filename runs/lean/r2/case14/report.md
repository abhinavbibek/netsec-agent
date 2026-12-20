# Incident report: case14

- investigation: `case14-lean-20261219T015655` (lean config, standard run)
- record: `r0904749`
- **decision: attack**, suspected class **web**
- severity: low | assessment confidence: medium | human review: yes
- status: complete (stop: agent_done)

## Key findings

- *observed*: The flow exhibits an HTTP status error of 1, which is above the benign p95 (median 0.0, pct 100.0), as observed in OBS1. [OBS1]
- *model*: The model predicts a 'web' attack with a score of 1.0, and the conformal set is ['web'], as reported in DET2. [DET2]
- *model*: The SHAP analysis shows that http_status_error=1 contributes +5.136 to the web class, and files_total_bytes=274.0 contributes +2.265, both of which are strong positive features for the web class, as in SHAP3. [SHAP3]
- *knowledge*: Zeek's conn_state=SF indicates a normal TCP connection, as defined in KB4, which aligns with benign behavior, but the presence of an HTTP error in such a connection may suggest a malformed request or an attack like Slowloris, as described in KB6. [KB4, KB6]
- *knowledge*: KB5 explains that UDP connections (e.g., DNS) use SF as a state, but UDP lacks state, so the presence of SF in a TCP connection does not imply an attack, and may reflect benign background traffic. [KB5]

## Alternative explanations

- The observed conn_state=SF and http_status_error=1 are consistent with a normal TCP connection (SF) as documented in Zeek, where SF implies normal establishment and termination. The HTTP status error may arise from legitimate client-server interactions, such as a browser error or a misrouted request, especially if DNS or HTTP services are involved. KB5 notes that UDP connections (like DNS) use SF as a state, but without a clear service context, this could reflect benign background traffic. [OBS1, KB4, KB5]
- The model assigns a high score to the 'web' class (score 1.0) and attributes the prediction primarily to http_status_error=1 (+5.136) and files_total_bytes=274.0 (+2.265), both of which are above benign thresholds. However, the model's prediction is not supported by a significant contribution from duration or src_bytes, which are within normal ranges. This suggests the model may be overfitting to error indicators rather than real-world attack patterns. [SHAP3, DET2]

## Limitations

- The HTTP status error=1 is not inherently malicious and may result from legitimate client errors or misrouted requests, as supported by KB4 and KB5.
- The model's prediction relies heavily on http_status_error and file size, which are not unique to attacks and may be artifacts of normal service behavior.
- The flow record is a single connection, and no other flow-level or temporal patterns (e.g., rate of connections, repeated errors) are available to confirm an attack.
- The model's conformal set contains only 'web', but no evidence is provided to rule out benign or other attack types (e.g., probe) in the context of this flow.

## Recommended response

The flow shows signs of a web attack, likely due to an HTTP error and high file transfer, but the evidence is not sufficient to confirm an active attack. Given the lack of additional context (e.g., repeated errors, high volume of connections), and the possibility of benign service errors, human review is required to validate whether this is a real attack or a service-level anomaly.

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
- cited evidence ids resolving: 11/11
- claims flagged by the automatic check: 0/7
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

159.938 s, 6 llm calls, 4 tool calls, 9368 input / 1178 output tokens, 3964.107 J package energy (3627.273 J above idle), peak rss 6110.3 MB
