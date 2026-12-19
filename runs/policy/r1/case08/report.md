# Incident report: case08

- investigation: `case08-policy-20261219T160223` (policy config, standard run)
- record: `r0500917`
- **decision: attack**, suspected class **probe**
- severity: low | assessment confidence: medium | human review: no
- status: complete (stop: agent_done)

## Key findings

- *model*: The detector predicts a probe attack with high confidence. [DET1, SHAP2]
- *observed*: The connection state REJ is rare in benign traffic and is strongly associated with probing. [OBS9, KB3, KB6]
- *observed*: The destination port 43446 is not a known service port and is outside typical benign usage, supporting probe behavior. [OBS9, KB4]
- *observed*: The source byte and bandwidth metrics (src_bpp=44.0, src_ip_bytes=44) are below benign percentiles, indicating low-volume, one-way traffic typical of probing. [OBS9, SHAP2]
- *model*: The model explanation supports probe as the primary class with strong contributions from conn_state=REJ and dst_port=43446. [SHAP2]
- *knowledge*: The attack is consistent with active reconnaissance, as defined in MITRE ATT&CK T1595. [KB8]
- *knowledge*: The benign alternative is possible due to UDP DNS traffic, where conn_state=REJ may be a result of protocol-level state handling, not an attack. [KB4, KB5]

## Alternative explanations

- The connection state REJ and low src_bpp and src_ip_bytes values are consistent with a benign DNS query over UDP, as UDP has no TCP state, and DNS queries are typically short-lived and low-volume. KB4 notes that DNS over UDP uses port 53 and has no concept of state, which may explain the REJ state being benign in this context. [OBS9, KB4]

## Limitations

- The observed port 43446 is not a known service port, but DNS queries typically use port 53, and the presence of REJ in UDP traffic may be benign due to protocol-level state handling as described in KB4.
- The low src_bpp and src_ip_bytes values are below benign percentiles, but such values may occur in legitimate low-volume traffic, such as DNS queries or device discovery.

## Recommended response

Monitor for additional probe traffic on port 43446 or similar ports. Investigate if this is part of a broader reconnaissance campaign. Consider blocking port 43446 if it is not a known service.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| DET1 | run_detector | C3 | lgbm-5c-c170d7ef predicted probe, set ['probe'], scores {'benign': 5.398e-09, 'bruteforce': 2.706e-08, 'dos': 2.072e-07, 'probe': 1.0, 'web': 4.127e-10} |
| SHAP2 | explain_prediction | C5 | SHAP for probe (raw log-odds): duration +3.834, conn_state +3.288, dst_port +3.048, src_bpp +1.501, src_bytes +0.505 |
| KB3 | search_knowledge | C7 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB4 | search_knowledge | C7 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB5 | search_knowledge | C7 | zeek-conn-2: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 2) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB6 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB7 | search_knowledge | C9 | zeek-conn-2: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 2) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB8 | search_knowledge | C9 | mitre-t1595-1: Active Scanning, Technique T1595 (MITRE ATT&CK v20.1) <https://attack.mitre.org/techniques/T1595/> |
| OBS9 | inspect_traffic | C15 | r0500917: 7 features; off-benign: conn_state=REJ, dst_port=43446, src_bpp=44.0, src_ip_bytes=44 |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 15/15
- claims flagged by the automatic check: 0/8
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

280.678 s, 9 llm calls, 5 tool calls, 19630 input / 1525 output tokens, 6947.471 J package energy (6331.928 J above idle), peak rss 5166.2 MB
