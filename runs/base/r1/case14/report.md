# Incident report: case14

- investigation: `case14-base-20261218T213536` (base config, standard run)
- record: `r0904749`
- **decision: attack**, suspected class **web**
- severity: medium | assessment confidence: medium | human review: no
- status: complete (stop: agent_done)

## Key findings

- *observed*: The flow record shows an HTTP connection with a status error (http_status_error=1), which is a key indicator of a partial or malformed HTTP request. [OBS1, SHAP3, KB4]
- *model*: The model predicts the class as 'web' with a score of 1.0, and the conformal set is ['web'], indicating no ambiguity. [DET2, SHAP3]
- *model*: The SHAP analysis shows that http_status_error=1 contributes 5.136 to the prediction score, strongly supporting the 'web' class, while other features like src_bpp and duration also contribute positively. [SHAP3]
- *knowledge*: The knowledge passage KB4 explains that Slowloris attacks use incomplete HTTP requests to keep connections open, which matches the observed http_status_error=1 and the service being HTTP on port 80. [KB4]
- *observed*: The benign reference for http_status_error is 0.0, and the observed value of 1 is above the benign p95 (100.0 percentile), indicating it is an outlier in the benign distribution. [OBS1]
- *observed*: The duration (0.1074) is within the benign p05-p95 range, and the connection state 'SF' is common in benign flows, suggesting the connection was short and not a sustained attack. [OBS1]
- *knowledge*: The presence of a web service on port 80 with a status error is consistent with a web-based attack, such as Slowloris, rather than a DoS or probe attack, which would show different traffic patterns (e.g., high volume of SYN or ICMP packets). [OBS1, KB4]

## Alternative explanations

- The observed http_status_error=1 is consistent with a malformed or incomplete HTTP request, which is a hallmark of the Slowloris attack. However, this could also be a benign service behavior, such as a client-side timeout or a server-side error response during normal operation, especially if the connection was short-lived and the service is handling transient errors. [OBS1, KB4]
- The benign service of DNS (mDNS) or other background services may also use HTTP-like protocols or port 80, and a brief connection with a status error could be part of normal service discovery or configuration. Additionally, SYN flooding (KB6) involves half-open connections, but the observed conn_state='SF' and http_status_error=1 do not match the typical pattern of SYN flooding, which primarily involves high volume of SYN packets and no HTTP status errors. [OBS1, KB5, KB6]

## Limitations

- The attack is inferred from a single flow record, and the duration is very short (0.1074 seconds), which may not be sufficient to confirm a sustained attack like Slowloris.
- The benign share for http_status_error is 100.0, meaning no benign flows have this value, which may indicate a data gap or a rare error, but this does not rule out benign service behavior.
- The model's prediction is confident, but the SHAP contributions do not directly link to a specific attack vector beyond 'web', and no other features (e.g., packet rate, source IP patterns) are available to confirm the attack.

## Recommended response

Monitor for additional flows with similar patterns, especially from the same source IP, and consider deploying rate limiting or connection timeout policies on HTTP services to mitigate potential Slowloris attacks.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r0904749: 13 features; off-benign: http_status_error=1 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted web, set ['web'], scores {'benign': 2.309e-05, 'bruteforce': 2.408e-07, 'dos': 3.378e-06, 'probe': 5.592e-08, 'web': 1.0} |
| SHAP3 | explain_prediction | C7 | SHAP for web (raw log-odds): http_status_error +5.136, files_total_bytes +2.265, src_bpp +0.7539, duration +0.565, conn_state +0.4737 |
| KB4 | search_knowledge | C9 | imperva-slowloris-1: What is Slowloris? \| Examples & Mitigation Techniques (Imperva Learning Center) <https://www.imperva.com/learn/ddos/slowloris/> |
| KB5 | search_knowledge | C9 | rfc6762-1: RFC 6762: Multicast DNS (Sections 2 and 3) (IETF RFC Editor) <https://www.rfc-editor.org/rfc/rfc6762> |
| KB6 | search_knowledge | C9 | rfc4987-1: RFC 4987: TCP SYN Flooding Attacks and Common Mitigations (Section 2.2, Theory of Operation) (IETF RFC Editor) <https://www.rfc-editor.org/rfc/rfc4987> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 16/16
- claims flagged by the automatic check: 1/9
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

303.589 s, 6 llm calls, 4 tool calls, 14340 input / 1278 output tokens, 7512.437 J package energy (6570.482 J above idle), peak rss 9242.5 MB
