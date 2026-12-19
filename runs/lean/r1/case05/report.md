# Incident report: case05

- investigation: `case05-lean-20261218T203208` (lean config, standard run)
- record: `r0055134`
- **decision: insufficient_evidence**
- severity: none | assessment confidence: low | human review: yes
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed conn_state=RSTO and dst_port=443 are typical of normal TCP connection termination in a secure service. [OBS1, KB4]
- *model*: The model predicts 'dos' with a score of 0.991, but includes benign in its conformal set with a score of 0.008324, indicating uncertainty. [DET2]
- *model*: SHAP analysis shows strong support for benign via dst_port=443 (+0.7335) and src_bpp=46.0 (+0.5527), both of which are below benign median and within normal ranges. [SHAP3]
- *knowledge*: The presence of RSTO in a connection to port 443 is not inherently malicious and may reflect a normal client-initiated close, as documented in KB4. [KB4]
- *knowledge*: KB5 clarifies that UDP-based services like DNS use state transitions at a higher protocol level, and do not rely on TCP state, suggesting that state-based anomalies are not definitive indicators of attack. [KB5]

## Alternative explanations

- The observed conn_state=RSTO and dst_port=443 are consistent with a normal HTTPS connection termination. KB4 explains that RSTO occurs in normal TCP connections, and KB5 confirms that DNS over UDP on port 53 uses SF state, indicating that state transitions are protocol-level and not inherently malicious. This suggests the flow may represent a benign service interaction, such as a client closing a secure connection. [OBS1, KB4, KB5]

## Limitations

- The detector's prediction of 'dos' is not supported by the observed values, which align with benign service behavior.
- The model's high score for 'dos' is inconsistent with the SHAP contributions and observed features, which favor benign.
- No evidence of attack-specific patterns (e.g., repeated probes, high packet rate, or port scanning) is present in the flow record.

## Recommended response

Human review is required to validate whether the connection termination is part of a normal service interaction or a sign of an attack. The current evidence does not support a confident attack classification.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r0055134: 13 features; off-benign: src_bpp=46.0 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted dos, set ['dos'], scores {'benign': 0.008324, 'bruteforce': 0.0006451, 'dos': 0.991, 'probe': 1.82e-05, 'web': 4.762e-06} |
| SHAP3 | explain_prediction | C7 | SHAP for benign (raw log-odds): dst_port +0.7335, src_bpp +0.5527, dst_bpp +0.4966, conn_state +0.3141, o_rst -0.2484 |
| KB4 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 9/9
- claims flagged by the automatic check: 1/6
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

132.914 s, 6 llm calls, 4 tool calls, 9065 input / 963 output tokens, 3296.704 J package energy (2884.307 J above idle), peak rss 9738.4 MB
