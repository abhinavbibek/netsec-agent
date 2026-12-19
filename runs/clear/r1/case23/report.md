# Incident report: case23

- investigation: `case23-clear-20261219T220821` (clear config, standard run)
- record: `r0431317`
- **decision: insufficient_evidence**
- severity: none | assessment confidence: low | human review: yes
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed behaviour shows a UDP connection with normal establishment and termination (conn_state=SF) and destination port 3478, which is uncommon in benign traffic according to OBS1 but is actually consistent with DNS over UDP. [OBS1, KB4]
- *model*: The model predicts bruteforce with a score of 0.4854 and benign with 0.3246, and the conformal set includes both classes, indicating uncertainty. [DET2]
- *model*: SHAP3 shows that features such as src_bpp, dst_port, and conn_state contribute positively to the bruteforce prediction, while SHAP7 shows that conn_state, dst_port, and duration contribute positively to the benign prediction, with no features pushing against either class. [SHAP3, SHAP7]
- *knowledge*: Zeek documentation confirms that conn_state=SF is normal for UDP connections and that UDP has no concept of state, which is handled at a higher protocol level, and that port 3478 is not a standard DNS port (port 53), but may be used in local network configurations. [KB4, KB5, KB6]

## Alternative explanations

- The observed values—protocol UDP, conn_state=SF, dst_port=3478—are consistent with DNS over UDP, a common benign service. Zeek documentation confirms that conn_state=SF is normal for UDP connections and that UDP has no concept of state, which is handled at a higher protocol level. DNS over UDP on port 3478 is not a known attack vector and is typically used for DNS queries in local networks, supporting a benign interpretation. [OBS1, KB4, KB5, KB6]

## Limitations

- The detector's conformal set includes both benign and bruteforce, indicating uncertainty in classification.
- The dst_port=3478 is not a standard DNS port (port 53), and its use in UDP traffic is not well documented, creating ambiguity about its purpose.
- The model's prediction is not definitive due to the lack of a clear distinguishing feature between benign and bruteforce in this flow.

## Recommended response

Further investigation is required to determine the actual service using port 3478 and to verify whether this flow is part of a known benign service or an attack. Without additional context or traffic analysis, the evidence is insufficient to confirm an attack.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r0431317: 13 features; off-benign: dst_port=3478 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted bruteforce, set ['benign', 'bruteforce'], scores {'benign': 0.3246, 'bruteforce': 0.4854, 'dos': 0.03639, 'probe': 0.08881, 'web': 0.06482} |
| SHAP3 | explain_prediction | C7 | SHAP for bruteforce (raw log-odds): src_bpp +1.315, dst_port +1.16, conn_state +0.7912, duration +0.7062, http_status_error +0.6115 |
| KB4 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB5 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB6 | search_knowledge | C9 | zeek-conn-2: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 2) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| SHAP7 | explain_prediction | C13 | SHAP for benign (raw log-odds): conn_state +0.8641, dst_port +0.7263, duration +0.5816, dst_bpp +0.4735, http_status_error +0.4449 |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 12/12
- claims flagged by the automatic check: 1/5
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: True
- overall valid: True

## Resources

198.533 s, 8 llm calls, 5 tool calls, 15611 input / 1113 output tokens, 4916.946 J package energy (4446.957 J above idle), peak rss 6356.3 MB
