# Incident report: case06

- investigation: `case06-clear-20261219T211113` (clear config, standard run)
- record: `r1008087`
- **decision: attack**, suspected class **dos**
- severity: medium | assessment confidence: medium | human review: no
- status: complete (stop: agent_done)

## Key findings

- *observed*: The flow exhibits an uncommon connection state (conn_state=RSTR) in benign traffic, as observed in OBS1 and supported by KB4 and KB5. [OBS1, KB4, KB5]
- *model*: The detector confidently predicts a dos attack (predicted class 'dos') with a score of 1.0, and the conformal set is ['dos'], as per DET2. [DET2]
- *model*: The SHAP explanation shows that conn_state=RSTR contributes +2.313 log-odds to the dos prediction, which is a strong positive signal, while src_bpp=101.0 contributes -0.3382, pushing away from dos, as per SHAP3. [SHAP3]
- *observed*: The observed service is http (OBS1), and the flow has a dst_port=8080, which is uncommon in benign traffic (OBS1), suggesting a potential attack on a service port not typically used in standard web traffic. [OBS1]
- *knowledge*: The security interpretation is that a responder-initiated RST on a TCP connection with a non-standard port (8080) and a full handshake is consistent with a DoS attack, as per KB4 and KB5, which describe such behavior as abnormal in typical traffic. [KB4, KB5]

## Alternative explanations

- The observed conn_state=RSTR and history=ShADTar indicate a responder sent a RST after a handshake. According to KB4 and KB5, this is a known connection state in Zeek, where RSTRH (responder sent SYN-ACK followed by RST) or RSTOS0 (originator sent SYN then RST) are typically not seen in normal traffic. However, KB5 notes that such RSTs may occur in benign half-closed connections, especially if the responder terminates a connection early. This suggests a possible benign service termination rather than an attack. [OBS1, KB4, KB5]

## Limitations

- The detector's conformal set is only ['dos'], but the observed history (ShADTar) and connection state (RSTR) could be interpreted as benign service termination, as described in KB5.
- The model score for benign is extremely low (2.404e-06), but the SHAP contribution from src_bpp=101.0 is negative, which may indicate a feature that contradicts the attack hypothesis, suggesting a potential misalignment between model behavior and real-world causality.

## Recommended response

Block the flow or initiate DoS mitigation on the edge server, as the evidence supports a likely DoS attack. However, further monitoring of similar flows is recommended to confirm whether this behavior is consistent with attack patterns or benign service behavior.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r1008087: 13 features; off-benign: conn_state=RSTR, dst_port=8080 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted dos, set ['dos'], scores {'benign': 2.404e-06, 'bruteforce': 1.466e-07, 'dos': 1.0, 'probe': 7.338e-07, 'web': 1.627e-07} |
| SHAP3 | explain_prediction | C7 | SHAP for dos (raw log-odds): conn_state +2.313, is_GET_mthd +0.956, src_bytes +0.862, files_total_bytes +0.4957, dst_bpp +0.4149 |
| KB4 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | zeek-conn-2: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 2) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB6 | search_knowledge | C9 | zeek-conn-3: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – history field letters (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 11/11
- claims flagged by the automatic check: 1/6
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

165.866 s, 6 llm calls, 4 tool calls, 10132 input / 1005 output tokens, 4063.129 J package energy (3305.129 J above idle), peak rss 6550.1 MB
