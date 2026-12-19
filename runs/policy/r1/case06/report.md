# Incident report: case06

- investigation: `case06-policy-20261219T155527` (policy config, standard run)
- record: `r1008087`
- **decision: insufficient_evidence**
- severity: none | assessment confidence: low | human review: yes
- status: complete (stop: agent_done)

## Key findings

- *model*: The detector predicts a dos attack with high confidence (score 1.0 vs. benign 2.404e-06), and the only significant feature supporting this is conn_state=RSTR (+2.313 SHAP contribution). [DET1, SHAP3]
- *observed*: The observed connection state RSTR is common in benign traffic, such as during DNS or HTTP interactions, and is not unique to DoS attacks. [OBS2, KB4, KB5]
- *observed*: The service is HTTP on port 8080, which is a benign service, and the flow has normal duration, packet counts, and byte counts, indicating no anomalous behavior. [OBS2]
- *model*: The SHAP contribution for RSTR is the largest, but features like src_bytes=188.0 and files_total_bytes=0.0 are not indicative of a DoS attack and may reflect a normal request-response cycle. [SHAP3]
- *knowledge*: The presence of RSTR in a TCP connection with HTTP service on port 8080 is consistent with normal behavior, as documented in Zeek's connection state and history specifications. [KB4, KB6]

## Alternative explanations

- The connection state RSTR (reset) is a common occurrence in benign traffic, such as during DNS or HTTP interactions. Zeek documentation shows that RSTR is part of the connection state history and is used in normal protocol handshakes, especially when a connection is terminated cleanly. In the case of HTTP on port 8080, RSTR may result from a normal client-server interaction, such as a request that is completed or closed, rather than an attack. [OBS2, KB4, KB5]

## Limitations

- The detector's conformal set contains only one class ('dos'), but the observed value of conn_state=RSTR is common in benign traffic and not a reliable indicator of DoS.
- The model explanation attributes the prediction primarily to RSTR, which is not a unique or damaging signal in this context.
- No evidence of high packet rates, port scanning, or repeated failed login attempts (as in brute-force or probing) is present in the flow record.
- The service (HTTP on port 8080) is benign, and the flow duration and byte counts are within normal ranges, suggesting no attack activity.

## Recommended response

Human review is required to determine whether the RSTR event is part of a normal interaction or a sign of an attack. Without additional flow context (e.g., multiple flows, repeated patterns, or external logs), the current evidence does not support a classification of attack.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| DET1 | run_detector | C3 | lgbm-5c-c170d7ef predicted dos, set ['dos'], scores {'benign': 2.404e-06, 'bruteforce': 1.466e-07, 'dos': 1.0, 'probe': 7.338e-07, 'web': 1.627e-07} |
| OBS2 | inspect_traffic | C7 | r1008087: 13 features; off-benign: none |
| SHAP3 | explain_prediction | C9 | SHAP for dos (raw log-odds): conn_state +2.313, is_GET_mthd +0.956, src_bytes +0.862, files_total_bytes +0.4957, dst_bpp +0.4149 |
| KB4 | search_knowledge | C11 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C11 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB6 | search_knowledge | C11 | zeek-conn-3: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – history field letters (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 12/12
- claims flagged by the automatic check: 1/6
- failed tool calls kept in trace: 1
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

171.824 s, 7 llm calls, 5 tool calls, 12095 input / 1143 output tokens, 4258.813 J package energy (3891.544 J above idle), peak rss 6586.0 MB
