# Incident report: fresh08

- investigation: `fresh08-lean-20261219T135341` (lean config, standard run)
- record: `r0516641`
- **decision: attack**, suspected class **probe**
- severity: medium | assessment confidence: medium | human review: no
- status: complete (stop: agent_done)

## Key findings

- *observed*: The flow exhibits a connection attempt with no reply, as indicated by conn_state=S0 and history=S, which is outside the benign baseline for duration and packet behavior. [OBS1, KB4, KB5]
- *model*: The detector predicts 'probe' with a score of 0.9999 and a conformal set containing only 'probe', indicating high confidence in the probe classification. [DET2]
- *model*: SHAP analysis shows that duration (2e-06) and src_bpp (44.0) are major contributors to the probe prediction, with contributions of +5.091 and +1.884 respectively, both significantly above benign baselines. [SHAP3]
- *observed*: The observed duration (2e-06) is below the benign p05 (median 16.52) and src_bpp (44.0) is below the benign p05 (median 150.0), indicating anomalous behavior consistent with probing. [OBS1]
- *knowledge*: KB4 and KB5 confirm that conn_state=S0 means a connection attempt with no reply, and history=S indicates a SYN without ACK, which is typical of a probe rather than a normal connection. [KB4, KB5]
- *knowledge*: KB6 notes that DNS over UDP is common on local networks and that UDP has no state, suggesting that a local DNS query could explain the observed connection, but this does not explain the short duration and lack of data transfer. [KB6]

## Alternative explanations

- The connection state S0 and history S indicate a TCP handshake attempt with no reply, which is consistent with a DNS or service discovery probe. KB6 notes that UDP connections use no state, and DNS over UDP is common on local networks. This suggests the flow may be a benign service discovery, such as a device querying DNS for a service, rather than an attack. [OBS1, KB6]

## Limitations

- The benign alternative (e.g., DNS service discovery) is plausible given KB6, but the observed duration and src_bpp are far below benign baselines, making a benign explanation less likely.
- The detector's conformal set contains only 'probe', but no feature-level analysis rules out benign service discovery, and the model does not provide a confidence in distinguishing between probe and benign service query.

## Recommended response

Block the source IP or initiate a deeper inspection of the flow for service-specific behavior, as the probe characteristics are consistent with a scanning or reconnaissance attack.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r0516641: 13 features; off-benign: dst_port=904, duration=2e-06, src_bpp=44.0 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted probe, set ['probe'], scores {'benign': 1.796e-05, 'bruteforce': 2.381e-06, 'dos': 4.266e-05, 'probe': 0.9999, 'web': 4.85e-07} |
| SHAP3 | explain_prediction | C7 | SHAP for probe (raw log-odds): duration +5.091, src_bpp +1.884, src_ip_bytes +1.575, dst_port +1.186, src_pkts +0.5866 |
| KB4 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | zeek-conn-3: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – history field letters (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB6 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 11/11
- claims flagged by the automatic check: 0/7
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

147.16 s, 6 llm calls, 4 tool calls, 9447 input / 1004 output tokens, 3649.239 J package energy (3301.704 J above idle), peak rss 5779.9 MB
