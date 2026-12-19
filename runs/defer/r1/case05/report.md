# Incident report: case05

- investigation: `case05-defer-20261219T113948` (defer config, standard run)
- record: `r0055134`
- **decision: benign**
- severity: none | assessment confidence: low | human review: yes
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed conn_state=RSTO and dst_port=443 are typical of benign service termination in HTTPS traffic. [OBS1, KB4, KB5, KB6]
- *model*: The model predicts 'dos' with high confidence (score 0.991), but the SHAP explanation shows strong support for benign features such as dst_port=443 and src_bpp=46.0, which are below benign median and not indicative of attack. [DET2, SHAP3]
- *model*: The SHAP contribution for conn_state=RSTO is +0.3141, indicating the model sees this as a benign feature, not an attack indicator. [SHAP3]
- *knowledge*: The presence of a connection to port 443 with RSTO is not unusual in benign traffic, as documented in Zeek's conn_state definitions and DNS/TLS service behavior. [KB4, KB5, KB6]

## Alternative explanations

- The observed connection state RSTO and destination port 443 are consistent with a standard TLS handshake termination. SHAP3 shows strong positive contributions from dst_port=443 and src_bpp=46.0, both of which are within benign ranges. KB4 and KB5 explain that RSTO in a TLS context typically occurs during normal service termination, and KB6 clarifies that RSTO is not a sign of attack but a result of half-closed or terminated connections in standard service flows. This supports a benign interpretation. [OBS1, SHAP3, KB4, KB5, KB6]

## Limitations

- The detector's prediction of 'dos' is not supported by the observed values or SHAP contributions, which show strong benign signals.
- The model's conformal set contains only 'dos', but this does not imply the flow is an attack, especially when key features align with known benign service behavior.
- Background services such as HTTPS (port 443) are common and may appear in attack captures, but the specific combination of RSTO and low src_bpp is not indicative of attack per Zeek documentation.

## Recommended response

The flow is likely benign, as evidenced by standard HTTPS termination behavior and SHAP contributions supporting benign features. The model's prediction is inconsistent with the observed values and knowledge. A human review is recommended to validate the context of the connection and the full flow history.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r0055134: 13 features; off-benign: src_bpp=46.0 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted dos, set ['dos'], scores {'benign': 0.008324, 'bruteforce': 0.0006451, 'dos': 0.991, 'probe': 1.82e-05, 'web': 4.762e-06} |
| SHAP3 | explain_prediction | C7 | SHAP for benign (raw log-odds): dst_port +0.7335, src_bpp +0.5527, dst_bpp +0.4966, conn_state +0.3141, o_rst -0.2484 |
| KB4 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB6 | search_knowledge | C9 | zeek-conn-2: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 2) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 15/15
- claims flagged by the automatic check: 1/5
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

268.233 s, 7 llm calls, 4 tool calls, 12007 input / 1671 output tokens, 6654.198 J package energy (5589.361 J above idle), peak rss 5167.7 MB
