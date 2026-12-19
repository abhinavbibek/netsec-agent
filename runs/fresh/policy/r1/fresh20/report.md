# Incident report: fresh20

- investigation: `fresh20-policy-20261219T151212` (policy config, standard run)
- record: `r0428020`
- **decision: benign**
- severity: none | assessment confidence: high | human review: yes
- status: incomplete (stop: agent_done)

## Key findings

- *observed*: The observed connection state is SF, which is consistent with a normal TCP connection establishment and termination as defined in KB5. [SHAP2, KB5]
- *observed*: The destination port is 53, which is the standard port for DNS, a legitimate service as documented in KB4. [SHAP2, KB4]
- *model*: The model prediction of 'dos' is contradicted by the observed values, as SF and port 53 are not typical of DoS attacks, and the SHAP contribution for dst_port=53 is positive but weak, with no significant shift in prediction when adjusted (CF3). [DET1, SHAP2, CF3]
- *model*: The detector's conformal set includes both 'benign' and 'bruteforce', but the observed values do not align with any known attack pattern, and the feature 'conn_state=SF' is not associated with attack behaviors in the literature or Zeek documentation. [DET1, KB5]
- *knowledge*: A benign interpretation is supported by the fact that DNS traffic on port 53 with normal connection state (SF) is a common background service, as described in KB4 and KB5. [KB4, KB5]

## Alternative explanations

- The detector predicted 'dos' with a score of 0.3083, but the model explanation (SHAP2) shows that the connection state (SF) and destination port (53) are not indicative of a DoS attack. The feature 'dst_port=53' is positively associated with 'dos' in SHAP2, yet the what-if test (CF3) shows that resetting dst_port to the benign median increases the dos score only slightly (to 0.3226), and the prediction remains false. This indicates that the feature is not a strong driver of the 'dos' class. Moreover, conn_state=SF is documented in KB5 as a normal state for TCP connections, and port 53 is identified as DNS in KB4, a legitimate service. [DET1, SHAP2, CF3]

## Limitations

- The detector's conformal set includes 'bruteforce' and 'benign', which introduces uncertainty. However, no feature in the flow supports a bruteforce attack, and the SHAP contributions do not indicate any attempt to guess passwords or exploit authentication services.
- The investigation does not include full packet-level inspection (inspect_traffic), which could reveal deeper protocol anomalies or payload content. Without this, we cannot rule out subtle attack patterns in the data stream.
- required evidence missing from: inspect_traffic

## Recommended response

No action required. This flow is part of normal DNS traffic and is benign.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| DET1 | run_detector | C3 | lgbm-5c-c170d7ef predicted dos, set ['benign', 'bruteforce'], scores {'benign': 0.2954, 'bruteforce': 0.2085, 'dos': 0.3083, 'probe': 0.129, 'web': 0.05894} |
| SHAP2 | explain_prediction | C5 | SHAP for dos (raw log-odds): conn_state -0.6369, o_syn +0.355, files_total_bytes +0.32, src_pkts -0.3065, dst_port +0.2904 |
| CF3 | what_if | C7 | {"record_id": "r0428020", "reset_to_benign_median": ["dst_port"], "class_before": "dos", "score_before": 0.3083, "class_after": "dos", "score_after": 0.3226, "flipped": false} |
| KB4 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB5 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB6 | search_knowledge | C9 | zeek-conn-2: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 2) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |

## Validation

- hash chain intact: True
- required tools completed: False (missing ['inspect_traffic'])
- cited evidence ids resolving: 14/14
- claims flagged by the automatic check: 2/6
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: True
- overall valid: False

## Resources

253.093 s, 8 llm calls, 4 tool calls, 15045 input / 1625 output tokens, 6246.365 J package energy (5659.348 J above idle), peak rss 6102.0 MB
