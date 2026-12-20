# Incident report: case06

- investigation: `case06-lean-20261219T005505` (lean config, standard run)
- record: `r1008087`
- **decision: insufficient_evidence**
- severity: none | assessment confidence: low | human review: yes
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed connection state is RSTR, which is rare and typically occurs in normal TCP connections, not in DoS attacks. [OBS1, KB4]
- *observed*: The destination port 8080 is a common benign service, such as a local web server, not indicative of an attack. [OBS1, KB5]
- *model*: The model predicts 'dos' with a score of 1.0, but SHAP contributions show negative values for dst_port=8080 and conn_state=RSTR, which are features associated with normal behavior, contradicting the prediction. [DET2, SHAP3]
- *knowledge*: The attack technique described in KB6 (Slowloris) requires multiple connections and sustained incomplete requests, not a single flow with zero destination bytes and short duration. [KB6]
- *model*: The model's prediction is inconsistent with the observed values and the known behavior of normal connections, suggesting a misclassification. [DET2, SHAP3, KB4]

## Alternative explanations

- The observed connection state RSTR and destination port 8080 are typical of normal HTTP traffic. Zeek documentation (KB4) states that conn_state=RSTR is rare and usually occurs in normal TCP connections, especially when a connection is reset due to client or server behavior. KB5 confirms that DNS over UDP on port 53 uses state SF, indicating that RSTR is not a typical state for standard services. This suggests the flow may represent a benign connection with a reset, not an attack. [OBS1, KB4, KB5]
- The model predicts 'dos' with a score of 1.0 and a conformal set of ['dos'], but SHAP contributions show negative values for dst_port=8080 and conn_state=RSTR, which are features associated with normal behavior. KB6 describes Slowloris as an attack that establishes multiple connections with incomplete HTTP requests and uses a reset (RSTR) to maintain connections. However, this attack typically involves multiple flows and sustained activity, not a single flow with minimal duration and zero destination bytes. The model's prediction is inconsistent with the observed values and may be overfitting to rare patterns. [DET2, SHAP3, KB6]

## Limitations

- The detector's prediction is based on a single flow with minimal data (duration=0.09567, dst_bytes=0.0), which is insufficient to confirm a DoS attack.
- The model's conformal set contains only 'dos', but SHAP values indicate features associated with benign behavior, creating a conflict between model and observation.
- The attack technique described in KB6 (Slowloris) requires sustained activity and multiple connections, not a single flow with a reset and zero data transfer.

## Recommended response

The evidence is insufficient to confirm an attack. The observed connection is consistent with normal behavior, and the model's prediction is contradicted by SHAP values and Zeek documentation. A human review is required to assess whether this flow is part of a larger attack pattern or a benign reset event.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r1008087: 13 features; off-benign: none |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted dos, set ['dos'], scores {'benign': 2.404e-06, 'bruteforce': 1.466e-07, 'dos': 1.0, 'probe': 7.338e-07, 'web': 1.627e-07} |
| SHAP3 | explain_prediction | C7 | SHAP for benign (raw log-odds): dst_port -0.4906, r_rst -0.4434, conn_state -0.402, duration +0.2277, is_GET_mthd -0.2257 |
| KB4 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB6 | search_knowledge | C9 | imperva-slowloris-1: What is Slowloris? \| Examples & Mitigation Techniques (Imperva Learning Center) <https://www.imperva.com/learn/ddos/slowloris/> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 16/16
- claims flagged by the automatic check: 0/7
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

151.536 s, 6 llm calls, 4 tool calls, 9137 input / 1135 output tokens, 3755.778 J package energy (3321.349 J above idle), peak rss 9763.4 MB
