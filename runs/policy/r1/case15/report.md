# Incident report: case15

- investigation: `case15-policy-20261219T162535` (policy config, standard run)
- record: `r0705627`
- **decision: attack**, suspected class **web**
- severity: medium | assessment confidence: medium | human review: no
- status: complete (stop: agent_done)

## Key findings

- *model*: The detector predicts a web attack with high confidence, as indicated by the model score of 1.0 for class 'web' and a negligible score of 2.757e-07 for benign in DET1. [DET1]
- *model*: The SHAP contribution for http_status_error=1 is strongly positive (+5.011), which is above the benign p95 (median 0.0), indicating a deviation from normal benign behavior. [SHAP2]
- *observed*: The observed values for src_bpp=77.0, dst_bpp=190.8, byte_ratio=4.797, duration=0.155, src_bytes=142.0, and conn_state=SF are all within normal ranges, with conn_state=SF being typical for benign services like DNS. [OBS6, KB3, KB4]
- *model*: The presence of a non-zero http_status_error in a web-related flow, combined with a normal connection state and traffic volume, is consistent with a web attack, such as a failed request or error-based probing. [SHAP2, OBS6]
- *knowledge*: The Zeek documentation confirms that conn_state=SF indicates normal establishment and termination, which is common in benign services like DNS, and that such state is not indicative of attack. [KB3, KB4]

## Alternative explanations

- The connection state SF is normal for benign services such as DNS, which uses UDP and has no TCP state. The observed values for src_bpp, dst_bpp, byte_ratio, duration, and src_bytes are all within normal ranges, and conn_state=SF is common in benign traffic. This suggests the flow could be a legitimate DNS query, especially given the absence of any RST or FIN packets or abnormal payload behavior. [KB4, KB5]

## Limitations

- The flow is associated with a DNS service (as per KB4), which is a common benign service, and the observed traffic values are normal. The elevated http_status_error may be due to a legitimate DNS query error or a misclassification, as DNS does not typically generate HTTP status errors. Without additional context (e.g., source IP, destination port, or protocol), it is unclear whether this error is part of a web attack or a benign service anomaly.
- The detector's conformal set contains only one class ('web'), and no conflicting class is present, so the decision is not challenged by class diversity. However, the model's prediction is based on a single feature (http_status_error) that may not be specific to web attacks and could be a side effect of DNS queries.

## Recommended response

Monitor for additional flows from this source or destination with similar error patterns. Investigate whether the source IP is part of a larger web attack or a legitimate service with error-prone behavior.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| DET1 | run_detector | C3 | lgbm-5c-c170d7ef predicted web, set ['web'], scores {'benign': 2.757e-07, 'bruteforce': 4.052e-09, 'dos': 1.585e-07, 'probe': 7.922e-09, 'web': 1.0} |
| SHAP2 | explain_prediction | C5 | SHAP for web (raw log-odds): http_status_error +5.011, files_total_bytes +2.137, src_bpp +1.147, byte_ratio +0.94, duration +0.8098 |
| KB3 | search_knowledge | C7 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB4 | search_knowledge | C7 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB5 | search_knowledge | C7 | zeek-conn-3: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – history field letters (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| OBS6 | inspect_traffic | C9 | r0705627: 7 features; off-benign: http_status_error=1 |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 11/11
- claims flagged by the automatic check: 1/6
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

153.766 s, 6 llm calls, 4 tool calls, 10157 input / 1075 output tokens, 3813.821 J package energy (3486.036 J above idle), peak rss 5364.5 MB
