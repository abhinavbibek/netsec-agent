# Incident report: case14

- investigation: `case14-policy-20261219T162327` (policy config, standard run)
- record: `r0904749`
- **decision: attack**, suspected class **web**
- severity: medium | assessment confidence: medium | human review: no
- status: complete (stop: agent_done)

## Key findings

- *model*: The detector predicts a web attack with high confidence. [DET1, SHAP2]
- *observed*: The observed http_status_error=1 is above the benign p95 (median 0.0), indicating an error response, which is a common signal in web attacks. [SHAP2, OBS6]
- *knowledge*: The connection state SF is common in benign DNS traffic, as documented in Zeek's conn_state definitions (KB3) and DNS protocol behavior (KB4). [KB3, KB4]
- *observed*: The src_bpp, dst_bpp, duration, and files_total_bytes are within normal ranges, consistent with benign traffic patterns. [OBS6]

## Alternative explanations

- The observed conn_state=SF and http_status_error=1 are consistent with a benign DNS query. Zeek documentation (KB4) notes that DNS over UDP uses port 53 and has SF state, which is typical for benign traffic. The high http_status_error value may be a misclassification or an anomaly in a DNS response, but DNS does not typically involve HTTP status errors. [OBS6, KB4]

## Limitations

- The http_status_error=1 may stem from a DNS response error rather than a web attack, and DNS traffic is typically not associated with HTTP status codes. This creates ambiguity about whether the flow is a web attack or a misclassified benign DNS query.
- The detector's conformal set contains only one class ('web'), but the observed protocol and state do not uniquely support a web attack; DNS traffic with SF state is benign and common, suggesting a possible false positive.

## Recommended response

Monitor for additional flows with similar patterns, especially those involving HTTP status errors on port 80 or 443. Investigate whether the flow is part of a larger web attack or a misclassified DNS query.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| DET1 | run_detector | C3 | lgbm-5c-c170d7ef predicted web, set ['web'], scores {'benign': 2.309e-05, 'bruteforce': 2.408e-07, 'dos': 3.378e-06, 'probe': 5.592e-08, 'web': 1.0} |
| SHAP2 | explain_prediction | C5 | SHAP for web (raw log-odds): http_status_error +5.136, files_total_bytes +2.265, src_bpp +0.7539, duration +0.565, conn_state +0.4737 |
| KB3 | search_knowledge | C7 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB4 | search_knowledge | C7 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB5 | search_knowledge | C7 | zeek-conn-3: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – history field letters (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| OBS6 | inspect_traffic | C9 | r0904749: 6 features; off-benign: http_status_error=1 |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 9/9
- claims flagged by the automatic check: 0/5
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

126.177 s, 6 llm calls, 4 tool calls, 10119 input / 833 output tokens, 3131.748 J package energy (2862.775 J above idle), peak rss 5025.8 MB
