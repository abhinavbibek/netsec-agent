# Incident report: case09

- investigation: `case09-clear-20261219T212405` (clear config, standard run)
- record: `r0499172`
- **decision: attack**, suspected class **probe**
- severity: medium | assessment confidence: medium | human review: no
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed connection state is REJ, which is rare in benign traffic (0.0% of benign flows) and indicates a rejected connection attempt. [OBS1]
- *model*: The detector predicts a probe with a score of 1.0, and the conformal set contains only 'probe', indicating high confidence in this classification. [DET2]
- *model*: The SHAP explanation shows that duration (9.2e-05), conn_state=REJ, src_bpp=44.0, dst_port=8042, and src_ip_bytes=88 contribute positively to the probe prediction, with no opposing features. [SHAP3]
- *observed*: The destination port 8042 is rare in benign traffic (0.0% of benign flows), and such non-standard ports are often used in probing or attack activity. [OBS1, KB4]
- *observed*: The short duration (9.2e-05) is below the 5th percentile of benign flows (median 16.52), indicating an atypical flow that is inconsistent with normal service behavior. [OBS1]
- *model*: The probe classification is supported by the SHAP contributions, which show that the duration, connection state, and source bandwidth are key drivers of the prediction, consistent with probing behavior. [SHAP3]
- *knowledge*: The attack technique of probing is consistent with known attack patterns such as Slowloris, which establishes multiple connections with incomplete HTTP headers to exhaust server resources, as described in KB6. [KB6]
- *knowledge*: The use of a non-standard port (8042) and a rejected connection (REJ) is not typical of benign services, which are usually associated with standard ports like 80 or 443, as per KB4 and KB5. [OBS1, KB4, KB5]

## Alternative explanations

- The connection state REJ and destination port 8042 are observed, and Zeek documentation indicates that conn_state=REJ typically occurs during connection attempts. KB5 notes that DNS over UDP uses port 53, and while port 8042 is uncommon, it is not ruled out for internal services. A benign explanation could be a short-lived internal service or diagnostic tool using a non-standard port, especially if the flow is part of a local network service discovery or configuration. [OBS1, KB4, KB5]

## Limitations

- The flow has no payload bytes (src_bytes=0.0, dst_bytes=0.0), which limits the ability to confirm if it is part of a larger attack or a benign service using minimal data.
- The destination port 8042 is not explicitly defined in known services, and without additional context, it cannot be definitively ruled out as a benign internal service.
- The detector's prediction is based on a single flow, and a single probe event does not confirm a sustained or damaging attack.

## Recommended response

Monitor for additional probe attempts on port 8042 or other non-standard ports. Investigate if this port is used by internal services or if it is exposed to external traffic. If multiple such flows are observed, escalate to a higher severity attack response.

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
- claims flagged by the automatic check: 1/9
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

178.411 s, 6 llm calls, 4 tool calls, 10098 input / 1200 output tokens, 4419.982 J package energy (3598.46 J above idle), peak rss 5009.2 MB
