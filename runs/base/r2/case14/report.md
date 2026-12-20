# Incident report: case14

- investigation: `case14-base-20261219T015226` (base config, standard run)
- record: `r0904749`
- **decision: attack**, suspected class **web**
- severity: medium | assessment confidence: medium | human review: no
- status: complete (stop: agent_done)

## Key findings

- *observed*: The flow record shows an HTTP connection with http_status_error=1, which is above the benign p95 (100.0%) as observed in OBS1. [OBS1, SHAP3]
- *model*: The model predicts the class as 'web' with a raw score of 5.525 and a contribution of 5.136 from http_status_error, which is a strong indicator of a web-based attack as per SHAP3. [DET2, SHAP3]
- *knowledge*: The attack is interpreted as a Slowloris DoS variant, as described in KB4, where incomplete HTTP requests are sent to keep connections open, matching the observed http_status_error=1. [KB4]
- *knowledge*: The benign alternative is not supported, as KB5 and KB6 describe unrelated services (mDNS and XSS) that do not explain the observed values or the HTTP status error in this context. [KB5, KB6]

## Alternative explanations

- The observed http_status_error=1 is above the benign p95 (100.0%) and is strongly supported by SHAP (5.136), but KB5 describes mDNS DNS queries on port 5353, which is unrelated to HTTP status errors. This suggests that the error may be a benign service behavior, such as a local DNS query, rather than an attack. However, no such service is indicated in the flow record. [OBS1, SHAP3, KB5]
- The presence of an HTTP connection with http_status_error=1 could be interpreted as a cross-site scripting (XSS) attack, as described in KB6. However, XSS typically involves user input injection and is not associated with a single connection with a short duration and low packet counts. The observed values (duration=0.1074, src_pkts=14, dst_pkts=12) are inconsistent with the volume and duration of a typical XSS attack. [OBS1, SHAP3, KB6]

## Limitations

- The flow record contains only one connection, and the duration (0.1074) and packet counts (14/12) are low, which may not reflect a sustained attack. This limits the ability to confirm a DoS attack over time.
- The model's prediction of 'web' is not supported by any feature that is clearly malicious or out of bounds in other classes (e.g., dos, probe, bruteforce), and the conformal set only includes 'web'. However, the benign share for http_status_error is 100.0%, which contradicts the observed value.
- The knowledge base passage KB4 describes Slowloris, but does not specify the exact conditions under which http_status_error=1 occurs in a connection record. This introduces uncertainty about whether the error is a direct indicator of the attack.

## Recommended response

Block the source IP and monitor for further connections with http_status_error=1 and high duration. Deploy rate-limiting on HTTP ports to mitigate potential Slowloris attacks.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r0904749: 13 features; off-benign: http_status_error=1 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted web, set ['web'], scores {'benign': 2.309e-05, 'bruteforce': 2.408e-07, 'dos': 3.378e-06, 'probe': 5.592e-08, 'web': 1.0} |
| SHAP3 | explain_prediction | C7 | SHAP for web (raw log-odds): http_status_error +5.136, files_total_bytes +2.265, src_bpp +0.7539, duration +0.565, conn_state +0.4737 |
| KB4 | search_knowledge | C9 | imperva-slowloris-1: What is Slowloris? \| Examples & Mitigation Techniques (Imperva Learning Center) <https://www.imperva.com/learn/ddos/slowloris/> |
| KB5 | search_knowledge | C9 | rfc6762-1: RFC 6762: Multicast DNS (Sections 2 and 3) (IETF RFC Editor) <https://www.rfc-editor.org/rfc/rfc6762> |
| KB6 | search_knowledge | C9 | owasp-xss-1: Cross Site Scripting (XSS) (OWASP Foundation) <https://owasp.org/www-community/attacks/xss/> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 13/13
- claims flagged by the automatic check: 0/6
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

267.256 s, 6 llm calls, 4 tool calls, 14279 input / 1103 output tokens, 6615.557 J package energy (6052.711 J above idle), peak rss 5752.6 MB
