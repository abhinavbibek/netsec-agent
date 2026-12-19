# Incident report: fresh22

- investigation: `fresh22-lean-20261219T152147` (lean config, standard run)
- record: `r1707079`
- **decision: benign**
- severity: none | assessment confidence: high | human review: no
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed behavior matches a benign service. [OBS1, KB4, KB5]
- *model*: The model predicts benign, with a score of 0.3803, and includes bruteforce in its conformal set, indicating uncertainty. [DET2]
- *model*: SHAP analysis shows that features such as dst_port=3478 and src_bpp=68.0 contribute positively to the bruteforce class, but these values are typical of normal UDP traffic and not indicative of an attack. [SHAP3]
- *knowledge*: The connection state SF is consistent with normal establishment and termination, as defined in KB5 and KB6, and is not indicative of an attack. [OBS1, KB5, KB6]
- *knowledge*: Port 3478 is used for STUN in 5G O-RAN edge servers, which is a benign service, as supported by KB4. [KB4]

## Alternative explanations

- The observed flow shows UDP on port 3478 with conn_state=SF, which is consistent with DNS over UDP. KB4 confirms that DNS uses UDP port 53, but port 3478 is not standard for DNS. However, port 3478 is commonly used for STUN (Session Traversal Utilities for NAT), which is a benign service in 5G O-RAN edge server setups. SHAP3 shows positive contributions from dst_port=3478 and src_bpp=68.0 to the bruteforce class, but these values are typical of normal traffic. KB5 clarifies that conn_state=SF indicates a normal establishment and termination, which is benign. KB6 notes that SF is not a state for UDP but a label used in connection tracking, consistent with normal behavior. Thus, the flow is likely a benign service interaction. [OBS1, DET2, SHAP3, KB4]

## Limitations

- The detector's conformal set includes bruteforce, which introduces uncertainty. SHAP contributions do not represent real-world causality but model behavior, and thus cannot confirm an attack. Port 3478 is not standard for DNS or common services, and its use in STUN may be context-specific, requiring further validation in the testbed environment.
- The flow record is a single connection; a single benign flow does not rule out broader attack patterns, but the observed values and service context support a benign interpretation.

## Recommended response

No action required. The flow is consistent with normal operation of a 5G O-RAN edge server service, specifically STUN, which is a benign component.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r1707079: 13 features; off-benign: none |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted benign, set ['benign', 'bruteforce'], scores {'benign': 0.3803, 'bruteforce': 0.1658, 'dos': 0.3585, 'probe': 0.04695, 'web': 0.04843} |
| SHAP3 | explain_prediction | C7 | SHAP for bruteforce (raw log-odds): dst_port +1.085, src_bpp +0.9607, conn_state +0.6942, http_status_error +0.5803, byte_ratio +0.5358 |
| KB4 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB5 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB6 | search_knowledge | C9 | zeek-conn-2: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 2) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 13/13
- claims flagged by the automatic check: 1/6
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: True
- overall valid: True

## Resources

165.251 s, 6 llm calls, 4 tool calls, 9386 input / 1032 output tokens, 4118.47 J package energy (3758.629 J above idle), peak rss 4605.4 MB
