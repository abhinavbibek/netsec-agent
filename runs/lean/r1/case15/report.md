# Incident report: case15

- investigation: `case15-lean-20261218T214815` (lean config, standard run)
- record: `r0705627`
- **decision: attack**, suspected class **web**
- severity: medium | assessment confidence: medium | human review: yes
- status: complete (stop: agent_done)

## Key findings

- *observed*: The flow exhibits an HTTP status error of 1, which is above the benign p95 (median 0.0), indicating anomalous behavior. [OBS1, SHAP3]
- *model*: The model predicts a web attack with a score of 1.0 for web and negligible scores for benign and dos, with a conformal set of ['web'], indicating strong model confidence in a web attack. [DET2]
- *model*: The SHAP analysis shows that http_status_error=1 contributes +5.011 log-odds, the largest feature, followed by files_total_bytes=459.0 (+2.137), indicating that the model attributes the prediction to web attack behavior. [SHAP3]
- *knowledge*: Zeek's conn_state=SF indicates a normal TCP connection establishment and termination, which is benign in itself, but when combined with an HTTP error, it may suggest a malformed or incomplete request, consistent with a web attack like Slowloris. [OBS1, KB4]
- *knowledge*: The presence of an HTTP error in a web service flow, especially with high file transfer, may reflect a web attack such as Slowloris, which sends incomplete HTTP requests to exhaust server resources. [KB6]
- *model*: The flow is not a DoS, probe, or brute-force attack as indicated by the absence of high packet rates, port scans, or repeated login attempts in the observed data. [OBS1, DET2]

## Alternative explanations

- The observed conn_state=SF and http_status_error=1 are consistent with a normal TCP connection (SF) as documented in Zeek, where byte counts are present. DNS over UDP on port 53 may also use SF, and the HTTP error could be a benign service response, such as a 404 or 500 from a misconfigured web server, not necessarily an attack. [OBS1, KB4, KB5]

## Limitations

- The model's prediction is based on a single flow record, and the HTTP status error could be a benign service error (e.g., 404 or 500) rather than an attack.
- No packet-level inspection or sequence analysis is available to confirm whether the HTTP requests were incomplete or malformed as in Slowloris.
- The benign alternative (e.g., DNS or web service error) is supported by KB4 and KB5, which show that SF and HTTP errors can occur in normal operations.

## Recommended response

Monitor for additional flows with similar HTTP errors and incomplete requests. Conduct deeper inspection of the HTTP request/response sequences to confirm whether the attack is ongoing or a one-off error.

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
- cited evidence ids resolving: 12/12
- claims flagged by the automatic check: 1/7
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

146.072 s, 6 llm calls, 4 tool calls, 9349 input / 1024 output tokens, 3619.191 J package energy (3165.969 J above idle), peak rss 10536.6 MB
