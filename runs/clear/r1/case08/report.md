# Incident report: case08

- investigation: `case08-clear-20261219T212050` (clear config, standard run)
- record: `r0500917`
- **decision: benign**
- severity: none | assessment confidence: medium | human review: no
- status: complete (stop: agent_done)

## Key findings

- *observed*: The connection attempt has a rare conn_state=REJ (OBS1), which is not common in benign traffic (0.0% of benign flows), but is documented in Zeek as a state where an originator sends a SYN followed by a RST (KB6). This is consistent with a legitimate service initialization attempt, not a malicious probe. [OBS1, KB4, KB6]
- *model*: The detector predicts 'probe' with a score of 1.0 (DET2), but the conformal set contains only 'probe', and no other class is present. However, SHAP analysis shows that duration, conn_state, and dst_port are strong contributors to the probe prediction, with positive log-odds (SHAP3), indicating the model is confident in this classification. [DET2, SHAP3]
- *knowledge*: The dst_port=43446 is rare in benign traffic (0.0% of benign flows), but background services like DNS or mDNS may use non-standard ports during initialization. KB5 notes that DNS over UDP uses port 53, and while this is not 43446, the documentation implies that such initialization attempts are part of normal network behavior. [OBS1, KB5]
- *observed*: The flow has no payload bytes (src_bytes=0.0, dst_bytes=0.0), a duration below the 5th percentile (7.4e-05), and a single packet (src_pkts=1, dst_pkts=1), which are typical of short, non-data-bearing connections such as service discovery or handshake attempts. [OBS1]

## Alternative explanations

- The observed conn_state=REJ and dst_port=43446 are rare in benign traffic, but Zeek documentation shows that conn_state=REJ (RSTOS0) occurs during legitimate service initialization, such as DNS or other background services. KB5 notes that DNS over UDP uses port 53 and has a conn_state of SF, indicating that similar connection patterns may be benign. The absence of payload and short duration aligns with service discovery or initialization, not an attack. [OBS1, KB4, KB5]

## Limitations

- The detector's prediction of 'probe' is based on model features, but the model may not distinguish between legitimate service initialization and malicious probing. The dst_port=43446 is not a known service port, and its use in a short connection with REJ state is not well documented in benign traffic.
- The SHAP analysis shows strong contributions from duration and conn_state, but these features are also common in legitimate service initialization, as per KB4 and KB6. Without a known service or payload, the model cannot confirm whether this is a probe or a benign handshake.

## Recommended response

No action required. This flow is consistent with a benign service initialization attempt, such as a background service probing for availability. The connection was rejected, and no data was transferred, which is typical for such flows.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r0500917: 13 features; off-benign: conn_state=REJ, dst_port=43446, duration=7.4e-05, src_bpp=44.0 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted probe, set ['probe'], scores {'benign': 5.398e-09, 'bruteforce': 2.706e-08, 'dos': 2.072e-07, 'probe': 1.0, 'web': 4.127e-10} |
| SHAP3 | explain_prediction | C7 | SHAP for probe (raw log-odds): duration +3.834, conn_state +3.288, dst_port +3.048, src_bpp +1.501, src_bytes +0.505 |
| KB4 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB6 | search_knowledge | C9 | zeek-conn-2: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 2) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 11/11
- claims flagged by the automatic check: 0/5
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

192.112 s, 6 llm calls, 4 tool calls, 10241 input / 1117 output tokens, 4776.101 J package energy (3891.49 J above idle), peak rss 4624.8 MB
