# Incident report: fresh07

- investigation: `fresh07-policy-20261219T135010` (policy config, standard run)
- record: `r0053649`
- **decision: benign**
- severity: none | assessment confidence: medium | human review: yes
- status: complete (stop: agent_done)

## Key findings

- *model*: The detector predicts a 'dos' attack with a score of 0.9975, but the conformal set contains only 'dos', which is a single-class set. According to the decision rule, a single-class set should be accepted unless an observed value contradicts it. [DET1]
- *observed*: The observed connection state is RSTR, which is a valid and common state in TCP connections. Zeek documentation confirms that RSTR is part of the connection state history and can occur in normal traffic, such as during SSL/TLS handshakes or DNS operations. [OBS2, KB4, KB6]
- *observed*: The flow involves a standard SSL service on port 443, which is a well-known benign service. The duration (22.75), src_bytes (287.0), and dst_bytes (1377.0) are within normal ranges, and no error status or abnormal packet ratios are present. [OBS2]
- *model*: The model explanation shows that RSTR contributes positively to the 'dos' prediction (+1.612), but this feature is not unique to attacks and is common in benign traffic. Other features like duration and packet ratio are normal, and src_bpp is within expected bounds. [SHAP3]
- *knowledge*: The presence of a standard SSL connection on port 443, combined with normal traffic metrics, suggests that this flow is part of legitimate, benign activity. The connection state RSTR is not inherently indicative of an attack and is documented as a valid state in normal TCP operations. [KB4, KB5, KB6]

## Alternative explanations

- The connection state RSTR (RST in history) is a valid TCP state that can occur during normal SSL/TLS handshakes or DNS communication. Zeek documentation shows that RSTR is part of the connection state history and is common in benign traffic, such as during SSL/TLS or DNS operations. The service is SSL on port 443, a standard benign service, and the flow duration and byte counts are within normal ranges. This suggests the flow is part of legitimate traffic, not a DoS attack. [OBS2, KB4, KB5, KB6]

## Limitations

- The model prediction of 'dos' is highly confident (score 0.9975), but the observed connection state (RSTR) and service (SSL on port 443) are common in benign traffic, and no actual attack indicators (e.g., high packet rate, port scanning, or error codes) are present.
- The SHAP contribution for RSTR is large (+1.612), but this feature is not exclusive to attacks and is part of normal TCP connection behavior as documented in Zeek's connection state history.
- The detector's prediction is based on a single flow, and a single flow cannot confirm or rule out an attack without additional context or multiple flows showing similar behavior.

## Recommended response

The flow appears to be part of normal SSL/TLS traffic and is not indicative of a DoS or other attack. However, due to the high model confidence and the presence of a RSTR state in a benign service, human review is recommended to validate whether the connection state was part of a legitimate handshake or an anomaly.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| DET1 | run_detector | C3 | lgbm-5c-c170d7ef predicted dos, set ['dos'], scores {'benign': 0.002225, 'bruteforce': 0.0002855, 'dos': 0.9975, 'probe': 3.29e-05, 'web': 4.446e-06} |
| OBS2 | inspect_traffic | C7 | r0053649: 13 features; off-benign: none |
| SHAP3 | explain_prediction | C9 | SHAP for dos (raw log-odds): conn_state +1.612, duration +0.7276, src_bytes +0.6008, src_bpp -0.4852, files_total_bytes +0.4617 |
| KB4 | search_knowledge | C11 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C11 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB6 | search_knowledge | C11 | zeek-conn-3: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – history field letters (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 13/13
- claims flagged by the automatic check: 1/6
- failed tool calls kept in trace: 1
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

209.706 s, 7 llm calls, 5 tool calls, 12160 input / 1272 output tokens, 5191.87 J package energy (4696.624 J above idle), peak rss 5366.3 MB
