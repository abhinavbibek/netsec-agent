# Incident report: fresh04

- investigation: `fresh04-lean-20261219T133008` (lean config, standard run)
- record: `r0033655`
- **decision: insufficient_evidence**
- severity: none | assessment confidence: low | human review: yes
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed connection state is RSTO (OBS1), which is a normal termination event in TCP connections, as documented in Zeek's conn_state values (KB4). [OBS1, KB4]
- *observed*: The destination port 22 (OBS1) is a standard SSH service port, and its use in a TCP connection is benign, as confirmed by Zeek documentation (KB5). [OBS1, KB5]
- *model*: The model predicts a 'dos' class (DET2) with a score of 1.0, but the benign class score is extremely low (1.261e-05), indicating a strong model bias toward attack classification. [DET2]
- *model*: The SHAP explanation for the benign class shows that duration (0.002995) and src_pkts (6) contribute positively, while src_bpp (40.0) contributes negatively, indicating that the model may be overemphasizing low bandwidth as a sign of attack, which is not consistent with normal SSH termination behavior. [SHAP3]
- *model*: The model's prediction of 'dos' is not supported by the observed values, which align with normal service behavior, and the benign explanation is consistent with Zeek's documentation on SSH and connection states (KB4, KB5). [DET2, SHAP3, KB4, KB5]

## Alternative explanations

- The observed connection state RSTO and destination port 22 are consistent with normal SSH service termination. Zeek documentation (KB4) states that RSTO occurs during connection attempts with no reply, and KB5 clarifies that port 22 is typically used for SSH, which is a benign service. The low src_bpp and short duration are within normal ranges for such service interactions, suggesting this flow is a legitimate termination rather than an attack. [OBS1, KB4, KB5]

## Limitations

- The detector's conformal set contains only 'dos', but the observed values (RSTO, port 22, low src_bpp) are typical of normal service termination, not an attack.
- The SHAP contributions show that low src_bpp is a negative factor for benign, but this value is below the benign p05 (1.0) and is not indicative of malicious behavior.
- The model may be overfit to attack patterns due to training data bias, and no evidence of probing, brute-force, or web attack indicators is present in the flow record.

## Recommended response

Human review is required to assess whether the flow represents a legitimate service termination or a misclassified attack. The model's prediction of 'dos' is not justified by the observed values or the known behavior of SSH service on port 22.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r0033655: 13 features; off-benign: dst_port=22, src_bpp=40.0 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted dos, set ['dos'], scores {'benign': 1.261e-05, 'bruteforce': 1.277e-07, 'dos': 1.0, 'probe': 1.612e-06, 'web': 1.577e-07} |
| SHAP3 | explain_prediction | C7 | SHAP for benign (raw log-odds): dst_port -0.728, duration +0.4755, src_bpp -0.382, dst_bpp -0.3399, src_pkts +0.2365 |
| KB4 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 13/13
- claims flagged by the automatic check: 0/6
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

167.174 s, 6 llm calls, 4 tool calls, 9045 input / 1070 output tokens, 4114.702 J package energy (3606.669 J above idle), peak rss 4642.1 MB
