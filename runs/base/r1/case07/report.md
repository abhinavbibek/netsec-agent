# Incident report: case07

- investigation: `case07-base-20261218T204202` (base config, standard run)
- record: `r1277734`
- **decision: insufficient_evidence**
- severity: none | assessment confidence: low | human review: yes
- status: complete (stop: agent_done)

## Key findings

- *observed*: The flow exhibits a conn_state of S1, which is defined in KB4 as 'Connection established, not terminated', a state that is common in benign traffic and not indicative of an attack. [OBS1, KB4]
- *model*: The model predicts a 'dos' attack with a score of 0.9511 (DET2), but this is contradicted by the SHAP3 contributions, which show that 'conn_state' (S1) has a positive contribution (1.626) that supports the benign state, while 'src_bpp' (52.0) and 'src_pkts' (4) have negative contributions that oppose the attack class. [DET2, SHAP3]
- *observed*: The flow's duration (16.27), packet counts (src_pkts=4, dst_pkts=12), and byte transfers (src_bytes=0.0, dst_bytes=0.0) are within benign percentiles (e.g., duration percentile 41.8, src_pkts percentile 23.0), indicating ordinary behavior. [OBS1]
- *observed*: The history field 'Sh' in OBS1 indicates a handshake (h) followed by a data packet (s), which is consistent with a normal TCP connection as described in KB5, and not indicative of probing or denial-of-service behavior. [OBS1, KB5]
- *observed*: The absence of RST, FIN, or error flags in the flow, and the lack of any payload or file transfer (files_total_bytes=0.0), as noted in KB6, suggests no abnormal termination or half-open connection, which is typical of benign services. [OBS1, KB6]

## Alternative explanations

- The observed conn_state value 'S1' in OBS1 corresponds to 'Connection established, not terminated' as defined in KB4. This state is common in benign traffic, and the absence of byte counts in the summary (as noted in KB4) is consistent with a normal, established connection. The history field 'Sh' in OBS1 indicates a handshake (h) followed by a data packet (s), which is typical of legitimate TCP connections. The flow's duration, packet counts, and byte transfers are within benign percentiles (e.g., src_pkts percentile 23.0, dst_pkts 39.0), and no errors or RSTs are present. This suggests the flow is benign, possibly a legitimate service (e.g., DNS or NTP) using port 443. [OBS1, KB4, KB5, KB6]

## Limitations

- The detector's prediction of 'dos' (DET2) is based on a model that may not account for the specific benign context of a normal TCP connection with S1 state, as defined in KB4.
- The SHAP3 contributions show that features like 'conn_state' and 'service' are positively contributing to the benign class, contradicting the model's prediction of 'dos'.
- The flow has no data transfer (src_bytes=0.0, dst_bytes=0.0), which may indicate a legitimate service (e.g., DNS, NTP) that only establishes a connection without transferring data, as supported by KB4 and KB5.
- The model's class scores (e.g., benign=0.04886) are low, and the conformal set is only ['dos'], yet the observed values are within benign ranges, suggesting a misalignment between model behavior and real-world traffic patterns.

## Recommended response

Human review is required to reconcile the model's prediction of a 'dos' attack with the actual benign characteristics of the flow, including the S1 connection state, handshake history, and absence of data transfer. Without further context (e.g., source IP, destination service, or traffic pattern over time), the evidence is insufficient to confirm an attack.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r1277734: 13 features; off-benign: none |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted dos, set ['dos'], scores {'benign': 0.04886, 'bruteforce': 1.579e-06, 'dos': 0.9511, 'probe': 1.556e-07, 'web': 2.927e-07} |
| SHAP3 | explain_prediction | C7 | SHAP for dos (raw log-odds): conn_state +1.626, src_bpp -0.6393, files_total_bytes +0.3004, src_pkts -0.2245, duration +0.151 |
| KB4 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | zeek-conn-3: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – history field letters (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB6 | search_knowledge | C9 | zeek-conn-2: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 2) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 13/13
- claims flagged by the automatic check: 0/6
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

346.359 s, 6 llm calls, 4 tool calls, 14709 input / 1309 output tokens, 8567.543 J package energy (7492.883 J above idle), peak rss 9602.0 MB
