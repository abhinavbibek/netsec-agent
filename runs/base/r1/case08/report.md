# Incident report: case08

- investigation: `case08-base-20261218T205035` (base config, standard run)
- record: `r0500917`
- **decision: attack**, suspected class **probe**
- severity: low | assessment confidence: medium | human review: no
- status: complete (stop: agent_done)

## Key findings

- *observed*: The connection state is REJ, which is extremely rare in benign traffic (OBS1: benign_share=0.00022), and is a strong indicator of a rejected connection attempt. [OBS1, KB4]
- *observed*: The destination port 43446 is rare in benign traffic (OBS1: benign_share=0.0), suggesting it is not a common service port, which is inconsistent with typical benign behavior. [OBS1, KB4]
- *model*: The detector confidently predicts the flow as a 'probe' (DET2: predicted_class='probe') with a score of 1.0, and no other class is in the conformal set (DET2: conformal_set=['probe']), indicating a high model confidence in this classification. [DET2]
- *model*: SHAP contributions show that duration (7.4e-05), conn_state (REJ), and dst_port (43446) strongly support the probe classification (SHAP3), with SHAP values of 3.834, 3.288, and 3.048 respectively, indicating these features significantly influence the model's decision. [SHAP3]
- *knowledge*: Zeek documentation (KB4) defines REJ as a connection attempt rejected, which is a typical behavior in probing attacks, where an attacker scans for open ports or services. [KB4]
- *knowledge*: Zeek documentation (KB5) notes that UDP connections, such as DNS, may show SF (normal establishment and termination) rather than REJ, suggesting that a REJ in a UDP context might be an anomaly, but this does not negate the possibility of a probe in a TCP context. [KB5]
- *knowledge*: Zeek documentation (KB6) describes RST and REJ states in detail, indicating that REJ is a distinct and intentional rejection, which is consistent with probing behavior rather than a benign connection attempt. [KB6]

## Alternative explanations

- The connection state REJ and destination port 43446 are rare in benign traffic, but Zeek documentation indicates that UDP connections (like DNS) may show SF (normal establishment and termination) rather than REJ. The observed behavior could reflect a legitimate DNS query or other background service, especially if the port is used for internal service discovery or configuration, which is common in benign operations. [OBS1, KB5]

## Limitations

- The destination port 43446 is not a well-known service port, and its use in a TCP connection is unusual. Without additional context (e.g., service name or application), it is difficult to confirm whether this port is used for a legitimate internal service or an attack.
- The model's prediction is based on statistical patterns and may not distinguish between a legitimate scan and a malicious probe, especially if the port is used by a benign service in a non-standard configuration.
- The benign reference data (OBS1) shows that duration is below the p05 percentile (0.002365), which is a weak signal, but the combination of REJ and rare port is more significant than any single feature.

## Recommended response

Block the source IP and port 43446 for probing activity, and monitor for further connection attempts on this port. Investigate whether this port is used by a legitimate internal service to avoid false positives.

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
- claims flagged by the automatic check: 0/8
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

315.083 s, 6 llm calls, 4 tool calls, 14538 input / 1224 output tokens, 7788.919 J package energy (6811.301 J above idle), peak rss 4961.4 MB
