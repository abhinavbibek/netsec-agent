# Incident report: fresh11

- investigation: `fresh11-policy-20261219T141630` (policy config, standard run)
- record: `r0426353`
- **decision: attack**, suspected class **bruteforce**
- severity: medium | assessment confidence: medium | human review: no
- status: complete (stop: agent_done)

## Key findings

- *model*: The detector predicts a brute-force attack with high confidence, as indicated by DET1: bruteforce score 1.0, benign score 3.015e-05, probe score 1.532e-05. [DET1]
- *model*: The model attributes strong support to the bruteforce class via SHAP2, with contributions of +5.984 for service=ftp, +1.846 for src_bpp=56.86, +1.147 for dst_port=21, and +0.7643 for duration=2.865, indicating that these features are key to the prediction. [SHAP2]
- *observed*: The observed service=ftp and dst_port=21 are atypical in benign traffic, as shown in OBS6 with benign shares of 0.0, suggesting this flow is not representative of normal benign activity. [OBS6]
- *knowledge*: The conn_state=SF is consistent with normal FTP traffic, as documented in KB3 and KB4, where SF denotes a normal establishment and termination of a TCP connection, which is standard for FTP. [KB3, KB4]
- *observed*: The flow's duration, bytes, and packet counts are within normal ranges (OBS6), indicating no anomalous traffic volume or duration that would suggest a DoS or probe. [OBS6]
- *observed*: The history=ShAdDaFf in OBS6 shows a typical FTP handshake sequence (SYN, SYN+ACK, ACK, data), which is consistent with normal FTP operation and not indicative of an attack. [OBS6, KB5]

## Alternative explanations

- The connection uses FTP over port 21 with conn_state=SF, which is normal for FTP. KB4 notes that UDP has no state, but TCP SF is standard for FTP. This suggests the flow is benign FTP traffic, not an attack. [OBS6, KB4]

## Limitations

- The service=ftp has a benign share of 0.0 in OBS6, which may indicate it is uncommon in benign traffic, but FTP is a legitimate service and can be used in benign operations.
- The detector's conformal set contains only one class (bruteforce), so the decision is valid unless an observed value contradicts it. However, the conn_state=SF and history=ShAdDaFf are consistent with normal FTP, which may suggest a benign use case.
- No evidence of a DoS, probe, or web attack is present in the traffic pattern or protocol behavior, and the model's prediction is based on service and port, which are not unique to attacks.

## Recommended response

Block FTP traffic on port 21 if it is not part of a known service, but further analysis of multiple flows is needed to confirm whether this is a genuine brute-force attempt or a legitimate service.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| DET1 | run_detector | C3 | lgbm-5c-c170d7ef predicted bruteforce, set ['bruteforce'], scores {'benign': 3.015e-05, 'bruteforce': 1.0, 'dos': 2.724e-06, 'probe': 1.532e-05, 'web': 4.968e-07} |
| SHAP2 | explain_prediction | C5 | SHAP for bruteforce (raw log-odds): service +5.984, src_bpp +1.846, dst_port +1.147, http_status_error +0.8438, duration +0.7643 |
| KB3 | search_knowledge | C7 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB4 | search_knowledge | C7 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB5 | search_knowledge | C7 | zeek-conn-3: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – history field letters (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| OBS6 | inspect_traffic | C13 | r0426353: 13 features; off-benign: service=ftp, dst_port=21 |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 10/10
- claims flagged by the automatic check: 0/7
- failed tool calls kept in trace: 1
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

199.846 s, 8 llm calls, 5 tool calls, 15087 input / 1297 output tokens, 4950.268 J package energy (4450.256 J above idle), peak rss 6124.0 MB
