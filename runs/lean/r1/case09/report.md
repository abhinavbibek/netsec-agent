# Incident report: case09

- investigation: `case09-lean-20261218T210308` (lean config, standard run)
- record: `r0499172`
- **decision: attack**, suspected class **probe**
- severity: low | assessment confidence: medium | human review: no
- status: complete (stop: agent_done)

## Key findings

- *model*: The flow record exhibits probe behavior as predicted by the detector. [DET2, SHAP3]
- *observed*: The duration (9.2e-05) is significantly below the benign median (16.52) and percentile (p05), indicating a short-lived connection, consistent with probing. [OBS1, SHAP3]
- *observed*: The connection state is REJ, which in Zeek indicates a rejected connection, a common behavior in probing attempts. [OBS1, KB4]
- *observed*: The destination port 8042 is non-standard and not associated with known benign services, increasing the likelihood of probing. [OBS1, KB5]
- *model*: The SHAP values show that duration, conn_state=REJ, and src_bpp=44.0 are strong contributors to the probe prediction, with contributions of +3.868, +3.373, and +1.664 respectively, indicating these features are central to the model's reasoning. [SHAP3]
- *model*: The model assigns a probe score of 1.0, with benign and DOS scores at 1.377e-07 and 2.287e-06, respectively, indicating a clear preference for probe over benign or DOS. [DET2]
- *knowledge*: The attack behavior is consistent with a probe, as described in the Imperva Slowloris example, where incomplete HTTP requests are sent to exhaust server resources, though this case does not show HTTP headers or full request patterns. [KB6]

## Alternative explanations

- The connection state REJ and dst_port=8042 may reflect a legitimate service on a non-standard port, such as a local internal service or a misconfigured service. Zeek's documentation indicates that conn_state=REJ is a rejected connection, which can occur in normal operations, especially if a service is not expected to accept connections on that port. DNS over UDP on port 53 (KB5) is a known benign service, but port 8042 is not standard, suggesting it may not be a known service, yet could still be legitimate. [OBS1, KB4, KB5]

## Limitations

- The flow record has zero bytes sent (src_bytes=0.0, dst_bytes=0.0), which may indicate a minimal or incomplete connection, but this could also be a benign service with no data transfer.
- No HTTP headers or request patterns are present in the traffic, which would strengthen a web attack claim. The absence of such data limits the ability to confirm a web-specific attack.
- The destination port 8042 is not a known service, and without service identification or context, it is unclear whether this is a legitimate internal service or a probe target.

## Recommended response

Block traffic to port 8042 on the edge server to prevent further probing attempts. Monitor for additional connections to this port or similar non-standard ports.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r0499172: 13 features; off-benign: conn_state=REJ, dst_port=8042, duration=9.2e-05, src_bpp=44.0 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted probe, set ['probe'], scores {'benign': 1.377e-07, 'bruteforce': 6.848e-08, 'dos': 2.287e-06, 'probe': 1.0, 'web': 1.383e-08} |
| SHAP3 | explain_prediction | C7 | SHAP for probe (raw log-odds): duration +3.868, conn_state +3.373, src_bpp +1.664, dst_port +1.034, src_ip_bytes +0.7759 |
| KB4 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB6 | search_knowledge | C9 | imperva-slowloris-1: What is Slowloris? \| Examples & Mitigation Techniques (Imperva Learning Center) <https://www.imperva.com/learn/ddos/slowloris/> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 14/14
- claims flagged by the automatic check: 0/8
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

154.851 s, 6 llm calls, 4 tool calls, 9384 input / 1101 output tokens, 3836.226 J package energy (3355.764 J above idle), peak rss 5068.4 MB
