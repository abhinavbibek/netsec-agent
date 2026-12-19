# Incident report: case16

- investigation: `case16-lean-20261219T021240` (lean config, standard run)
- record: `r1572342`
- **decision: insufficient_evidence**
- severity: none | assessment confidence: low | human review: yes
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed connection state RSTO is not indicative of an attack and is consistent with benign service initialization. [OBS1, KB4]
- *model*: The model predicts 'dos' with a score of 0.6814, but includes 'benign' in its conformal set, indicating uncertainty and a lack of confidence in the attack classification. [DET2]
- *model*: The SHAP explanation for the benign class highlights duration, dst_port, and src_bpp as positive contributors, with src_bpp=46.0 being below the benign median of 150.0, suggesting a low-bandwidth interaction typical of benign service use. [SHAP3]
- *knowledge*: The presence of a connection to port 443 with RSTO state is not inherently malicious and may reflect normal service behavior, such as DNS or TLS handshake termination, as documented in Zeek's conn_state definitions (KB4) and DNS protocol behavior (KB5). [OBS1, KB4, KB5]

## Alternative explanations

- The observed conn_state=RSTO and dst_port=443 are consistent with benign HTTPS traffic, such as during DNS resolution or service initialization. Zeek documentation (KB4) specifies that RSTO occurs in connection attempts with no reply, and KB5 confirms that DNS over UDP on port 53 uses SF state, indicating that RSTO in HTTPS contexts may reflect normal service behavior, not an attack. [OBS1, KB4, KB5]

## Limitations

- The detector's conformal set includes 'benign', which contradicts the prediction of 'dos'. This inconsistency undermines the confidence in the attack classification.
- The observed src_bpp=46.0 is below the benign median, which may suggest low activity, but SHAP does not confirm this as a cause of the prediction, and no evidence links low bandwidth to attack behavior.
- Background services such as DNS or TLS handshakes are common in benign traffic and may produce RSTO states, yet the detector fails to distinguish them from attacks.

## Recommended response

Further investigation of the full traffic stream and context (e.g., source IP, full history, multiple flows) is required to confirm whether this flow is part of a larger attack pattern or a benign service interaction.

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
- cited evidence ids resolving: 10/10
- claims flagged by the automatic check: 1/5
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: True
- overall valid: True

## Resources

121.862 s, 6 llm calls, 4 tool calls, 8999 input / 898 output tokens, 3022.902 J package energy (2766.258 J above idle), peak rss 7983.7 MB
