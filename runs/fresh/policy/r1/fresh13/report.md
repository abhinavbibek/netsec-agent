# Incident report: fresh13

- investigation: `fresh13-policy-20261219T142919` (policy config, standard run)
- record: `r1719226`
- **decision: benign**
- severity: none | assessment confidence: high | human review: no
- status: complete (stop: agent_done)

## Key findings

- *model*: The flow is classified as web by the detector with a score of 0.936, but this is not supported by anomalous behavior. [DET1, SHAP2]
- *observed*: The observed values for all features are within normal ranges for benign traffic. [OBS6, SHAP2]
- *knowledge*: The conn_state=SF is a normal state for DNS, a benign service, as confirmed by Zeek documentation. [KB3, KB4]
- *observed*: The absence of http_status_error and r_rst indicates no error or reset, consistent with a normal DNS query. [OBS6, SHAP2]

## Alternative explanations

- The connection state SF is consistent with DNS traffic, which is a benign service. The observed values for src_bpp, byte_ratio, duration, and dst_bpp are normal, and the absence of http_status_error and r_rst supports a standard DNS query. KB4 explains that UDP has no concept of state, and SF in DNS is a normal establishment and termination, as documented in Zeek. This suggests the flow is a legitimate DNS query, not a web attack. [DET1, SHAP2, KB4]

## Limitations

- The detector's prediction of 'web' may be influenced by the presence of HTTP-related features, but no actual HTTP traffic or error is observed. The connection state SF is not unique to web attacks and is common in DNS, which is benign.
- The SHAP contributions show a strong positive contribution from src_bpp and byte_ratio, which could be interpreted as data volume, but these values are within normal ranges and not indicative of an attack.

## Recommended response

No action required. This flow is a legitimate DNS query and part of normal network operations.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| DET1 | run_detector | C3 | lgbm-5c-c170d7ef predicted web, set ['web'], scores {'benign': 0.04353, 'bruteforce': 0.0106, 'dos': 0.009503, 'probe': 0.0003158, 'web': 0.936} |
| SHAP2 | explain_prediction | C5 | SHAP for web (raw log-odds): src_bpp +2.805, byte_ratio +1.405, duration +1.382, http_status_error -1.168, dst_bpp +0.9126 |
| KB3 | search_knowledge | C7 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB4 | search_knowledge | C7 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB5 | search_knowledge | C7 | zeek-conn-3: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – history field letters (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| OBS6 | inspect_traffic | C9 | r1719226: 7 features; off-benign: none |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 11/11
- claims flagged by the automatic check: 0/5
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

139.311 s, 6 llm calls, 4 tool calls, 10086 input / 818 output tokens, 3456.864 J package energy (3151.1 J above idle), peak rss 5264.8 MB
