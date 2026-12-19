# Incident report: fresh09

- investigation: `fresh09-lean-20261219T135846` (lean config, standard run)
- record: `r0483741`
- **decision: attack**, suspected class **probe**
- severity: low | assessment confidence: medium | human review: no
- status: complete (stop: agent_done)

## Key findings

- *observed*: The flow record shows a connection with conn_state=REJ and history=Sr, which is observed in the traffic and matches the definition of a reset packet in Zeek documentation (KB4, KB5). [OBS1, KB4, KB5]
- *model*: The detector predicts 'probe' with a score of 1.0, and the conformal set contains only 'probe', indicating a high confidence in this classification (DET2). [DET2]
- *model*: SHAP analysis shows that duration=0.000148, conn_state=REJ, and src_bpp=44.0 contribute positively to the probe prediction, with raw log-odds of +3.84, +3.533, and +1.678 respectively, indicating these features are strong indicators of probing behavior (SHAP3). [SHAP3]
- *observed*: The duration (0.000148) is below the benign p05 (median 16.52), and src_bpp=44.0 is below the benign p05 (median 150.0), suggesting anomalous behavior that deviates from typical benign traffic (OBS1). [OBS1]
- *knowledge*: The connection state REJ (RST) and history Sr are consistent with a probing attempt, as defined in Zeek documentation (KB4, KB5), where a reset packet after a SYN indicates a failed handshake, which is a common pattern in probe attacks (KB5). [KB4, KB5]
- *knowledge*: The use of port 1131 is not a known benign service, and no knowledge exists about such a port being used in a legitimate context (KB6), which increases suspicion of malicious intent. [KB6]

## Alternative explanations

- The connection state REJ (RST) and history Sr indicate a TCP reset packet, which may result from a legitimate service reset or a failed handshake. KB4 and KB5 explain that conn_state=REJ corresponds to a RST packet, and history=Sr (SYN, then RST) is consistent with a failed connection attempt. This could represent a benign service reset, such as a web server rejecting a malformed request, rather than an attack. [OBS1, KB4, KB5]

## Limitations

- The benign alternative explanation (a failed handshake due to a legitimate service reset) is supported by Zeek documentation (KB4, KB5), but the port 1131 and low duration are not typical of benign traffic. Without a known service mapping for port 1131, this remains speculative.
- The detector's conformal set contains only 'probe', but the model does not provide evidence for other attack types (e.g., DOS, brute-force), so the prediction is specific but not exhaustive. A follow-up on 'bruteforce' or 'web' would be needed if the attack were to be classified more precisely.

## Recommended response

The flow record is classified as a probe attack based on the observed connection state, duration, and bandwidth, supported by model predictions and Zeek documentation. However, the low duration and port 1131 suggest a possible benign service reset, and further context is needed to confirm the attack intent.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r0483741: 13 features; off-benign: conn_state=REJ, dst_port=1131, duration=0.000148, src_bpp=44.0 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted probe, set ['probe'], scores {'benign': 3.544e-07, 'bruteforce': 2.275e-08, 'dos': 6.713e-07, 'probe': 1.0, 'web': 1.688e-09} |
| SHAP3 | explain_prediction | C7 | SHAP for probe (raw log-odds): duration +3.84, conn_state +3.533, src_bpp +1.678, dst_port +1.334, src_ip_bytes +0.9188 |
| KB4 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | zeek-conn-3: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – history field letters (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB6 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 12/12
- claims flagged by the automatic check: 1/7
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

166.226 s, 6 llm calls, 4 tool calls, 9457 input / 1147 output tokens, 4095.911 J package energy (3703.347 J above idle), peak rss 6469.9 MB
