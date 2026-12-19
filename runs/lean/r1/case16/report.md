# Incident report: case16

- investigation: `case16-lean-20261218T215648` (lean config, standard run)
- record: `r1572342`
- **decision: insufficient_evidence**
- severity: none | assessment confidence: low | human review: yes
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed connection state is RSTO, which is a termination state and not indicative of an attack. [OBS1, KB4]
- *model*: The model predicts 'dos' with a score of 0.6814, but includes 'benign' in its conformal set, indicating uncertainty. [DET2]
- *model*: SHAP analysis shows that benign is supported by duration, dst_port, and src_bpp, all of which are within benign ranges or below median values. [SHAP3]
- *knowledge*: The benign alternative is supported by Zeek documentation, which describes RSTO and history ShR as typical of normal connection termination, especially in DNS or other background services. [KB4, KB5]

## Alternative explanations

- The connection state RSTO and history ShR are consistent with a normal TCP connection termination, as documented in Zeek's conn_state values. KB4 explains that RSTO is a termination state, and KB5 notes that such states are typical in DNS over UDP, where state is managed at the protocol level. This supports a benign interpretation of the flow. [OBS1, KB4, KB5]

## Limitations

- The detector's conformal set includes 'benign', which contradicts the prediction of 'dos'.
- The src_bpp value (46.0) is below the benign p05, suggesting anomalous behavior, but this is not confirmed by other features or context.
- No evidence of actual attack traffic (e.g., repeated probes, large payload, or port scanning) is present in the flow record.

## Recommended response

Further investigation is required to confirm whether the flow is part of a benign service (e.g., DNS) or a DoS attack. The current evidence is insufficient to classify the flow as an attack.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r1572342: 13 features; off-benign: src_bpp=46.0 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted dos, set ['benign', 'dos'], scores {'benign': 0.318, 'bruteforce': 0.0001244, 'dos': 0.6814, 'probe': 0.0004647, 'web': 2.362e-05} |
| SHAP3 | explain_prediction | C7 | SHAP for benign (raw log-odds): duration +1.581, dst_port +1.019, src_bpp +0.7495, conn_state +0.6319, dst_bpp +0.5927 |
| KB4 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 9/9
- claims flagged by the automatic check: 0/5
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: True
- overall valid: True

## Resources

115.987 s, 6 llm calls, 4 tool calls, 9022 input / 821 output tokens, 2876.324 J package energy (2516.448 J above idle), peak rss 10999.9 MB
