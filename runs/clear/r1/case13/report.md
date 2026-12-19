# Incident report: case13

- investigation: `case13-clear-20261219T213829` (clear config, standard run)
- record: `r1719376`
- **decision: attack**, suspected class **web**
- severity: medium | assessment confidence: medium | human review: no
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed connection state OTH (no SYN seen) is atypical for benign traffic, which occurs in only 1.5% of benign flows (OBS1). [OBS1, KB4]
- *model*: The model predicts 'web' with a score of 0.945 (DET2), and SHAP3 shows strong positive contributions from duration (212.0), src_bpp (60.22), dst_pkts (46), and conn_state=OTH, all of which support the web class. [DET2, SHAP3]
- *knowledge*: The high duration (212.0) and sustained data flow (46 packets each way) are consistent with web attack patterns such as slowloris or HTTP flood, as defined in KB5 and KB4. [OBS1, KB4, KB5]
- *model*: The absence of any RST or FIN in the history (r_rst=0, r_data=1) suggests a connection that remains open and active, which is typical of sustained web attacks rather than benign service interactions. [SHAP3, KB5]

## Alternative explanations

- conn_state=OTH with no SYN seen is atypical for benign traffic (1.5% of benign flows), and KB4 and KB5 define OTH as midstream traffic without handshake, which is inconsistent with normal service establishment. This suggests a non-standard connection, possibly due to a misbehaving client or benign service with abnormal behavior (e.g., a stale connection or misconfigured web server). [OBS1, KB4, KB5]

## Limitations

- The detector's conformal set contains only 'web', and no other class is considered, so the model does not rule out benign service behavior with abnormal traffic patterns.
- The attack is inferred from web-specific features, but without a full HTTP request/response payload or headers, we cannot confirm the actual web service being exploited.

## Recommended response

Block the source IP and monitor for further web-based traffic patterns. Conduct a deeper inspection of the HTTP payload if available.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r1719376: 13 features; off-benign: conn_state=OTH, duration=212.0 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted web, set ['web'], scores {'benign': 0.0001311, 'bruteforce': 0.0001328, 'dos': 0.05465, 'probe': 0.0001365, 'web': 0.945} |
| SHAP3 | explain_prediction | C7 | SHAP for web (raw log-odds): duration +1.724, src_bpp +1.683, dst_pkts +1.413, conn_state +1.152, r_data +0.6232 |
| KB4 | search_knowledge | C9 | zeek-conn-2: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 2) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | zeek-conn-3: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – history field letters (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB6 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 12/12
- claims flagged by the automatic check: 0/5
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

162.24 s, 6 llm calls, 4 tool calls, 10260 input / 872 output tokens, 4042.971 J package energy (3693.833 J above idle), peak rss 4656.4 MB
