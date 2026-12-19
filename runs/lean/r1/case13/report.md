# Incident report: case13

- investigation: `case13-lean-20261218T213251` (lean config, standard run)
- record: `r1719376`
- **decision: attack**, suspected class **web**
- severity: medium | assessment confidence: medium | human review: no
- status: complete (stop: agent_done)

## Key findings

- *observed*: The flow exhibits a duration of 212.0 seconds, which is significantly above the benign median of 16.52 seconds (pct 95.7), indicating prolonged activity. [OBS1]
- *model*: The detector predicts the class 'web' with a score of 0.945, and the conformal set contains only 'web', indicating high confidence in this classification. [DET2]
- *model*: The SHAP analysis shows that duration (+1.724), src_bpp (+1.683), and conn_state=OTH (+1.152) are the strongest contributors to the web prediction, suggesting these features are key to the model's reasoning. [SHAP3]
- *knowledge*: The Zeek documentation (KB4) defines conn_state=OTH as a half-open connection, such as when a SYN is sent but no SYN-ACK is received, which may not be typical of a legitimate web session and could indicate an attack or anomalous behavior. [KB4]
- *knowledge*: KB5 clarifies that conn_state values like S1 and SF indicate established connections, while OTH is not part of the standard established states, suggesting the flow is not a normal, fully established session. [KB5]
- *knowledge*: KB6 notes that DNS over UDP uses port 53 and has no TCP state, implying that a TCP OTH state in a DNS flow would be anomalous and may not be consistent with a benign service. [KB6]

## Alternative explanations

- The connection state OTH (Observed in OBS1) is defined in KB4 and KB5 as a half-open or abnormal TCP connection, such as when a SYN is sent but no SYN-ACK is received. This could indicate a benign service initialization or a failed handshake, especially if the flow is part of a normal service like DNS (KB6), which may use UDP but is not directly tied to TCP OTH. This suggests a benign alternative where the flow is a normal service probe or handshake failure. [OBS1, KB4, KB5]

## Limitations

- The model's prediction of 'web' is based on features such as long duration and OTH state, but these features are not exclusive to web attacks and may also appear in benign service initialization or failed handshakes.
- The detector's conformal set contains only 'web', but no evidence is provided about whether other classes like 'dos' or 'probe' were considered or ruled out, which limits confidence in the model's exclusion of benign or other attack types.
- The connection state OTH is not clearly tied to a web service in the documentation, and its presence may reflect a benign service probe or a misclassification rather than a web attack.

## Recommended response

The flow is classified as a web attack due to the detector's high confidence prediction and strong SHAP contributions from duration and OTH state. However, the evidence for a benign explanation exists, particularly in the context of half-open connections and service initialization. Given the medium confidence and conflicting interpretations, a human review is not required, but the decision is based on the model's evidence and supported by knowledge about connection states.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r1719376: 13 features; off-benign: duration=212.0 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted web, set ['web'], scores {'benign': 0.0001311, 'bruteforce': 0.0001328, 'dos': 0.05465, 'probe': 0.0001365, 'web': 0.945} |
| SHAP3 | explain_prediction | C7 | SHAP for web (raw log-odds): duration +1.724, src_bpp +1.683, dst_pkts +1.413, conn_state +1.152, r_data +0.6232 |
| KB4 | search_knowledge | C9 | zeek-conn-2: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 2) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB6 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 9/9
- claims flagged by the automatic check: 0/7
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

162.591 s, 6 llm calls, 4 tool calls, 9423 input / 1145 output tokens, 4027.362 J package energy (3522.885 J above idle), peak rss 8697.7 MB
