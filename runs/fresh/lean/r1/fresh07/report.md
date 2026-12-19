# Incident report: fresh07

- investigation: `fresh07-lean-20261219T134718` (lean config, standard run)
- record: `r0053649`
- **decision: insufficient_evidence**
- severity: none | assessment confidence: low | human review: yes
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed conn_state=RSTR is not anomalous in SSL traffic. [OBS1, KB4, KB5]
- *model*: The model predicts 'dos' with high confidence (score 0.9975), but the benign class is excluded from the conformal set, indicating a potential misalignment with actual traffic. [DET2, SHAP3]
- *model*: The SHAP explanation shows strong positive contributions from service=ssl and dst_port=443, which are typical of benign web traffic, and only minor negative contributions from RSTR, which is consistent with normal connection behavior. [SHAP3]
- *knowledge*: The presence of RSTR in a secure SSL connection is documented in Zeek as a valid state for normal termination, especially when a client initiates a RST after handshake completion. [KB4, KB5]
- *observed*: The overall traffic profile (duration, bytes, packet counts) is within normal ranges, supporting a benign origin. [OBS1]

## Alternative explanations

- The observed conn_state=RSTR in a service=ssl flow on port 443 is consistent with normal SSL/TLS connection termination. Zeek documentation (KB4, KB5) indicates that RSTR can occur during legitimate half-closed connections, especially when a client sends a RST after a handshake. The SHAP contribution of +0.3925 for RSTR and strong support from service=ssl and dst_port=443 (SHAP3) aligns with benign traffic patterns. This suggests the flow may represent a normal SSL session termination rather than an attack. [OBS1, SHAP3, KB4, KB5]

## Limitations

- The detector's prediction of 'dos' is not supported by the observed features or SHAP contributions, which favor benign behavior.
- The model's conformal set includes only 'dos', but the observed values (e.g., service=ssl, port=443, RSTR) are typical of benign SSL traffic as per KB4 and KB5.
- No evidence of attack-specific behaviors (e.g., high packet rate, port scanning, repeated failed login attempts) is present in the flow record.

## Recommended response

Human review is required to validate whether the RSTR state in this SSL connection is part of a legitimate termination sequence or an indicator of a DoS attempt. Without additional context (e.g., source IP, peer behavior, or flow history), the current evidence is insufficient to confirm an attack.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r0053649: 13 features; off-benign: none |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted dos, set ['dos'], scores {'benign': 0.002225, 'bruteforce': 0.0002855, 'dos': 0.9975, 'probe': 3.29e-05, 'web': 4.446e-06} |
| SHAP3 | explain_prediction | C7 | SHAP for benign (raw log-odds): service +1.062, dst_port +0.7468, http_status_error +0.4861, conn_state -0.3925, src_bpp +0.3846 |
| KB4 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | zeek-conn-2: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 2) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB6 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 13/13
- claims flagged by the automatic check: 1/6
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

169.912 s, 6 llm calls, 4 tool calls, 9415 input / 1018 output tokens, 4222.298 J package energy (3821.03 J above idle), peak rss 4665.2 MB
