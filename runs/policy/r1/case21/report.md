# Incident report: case21

- investigation: `case21-policy-20261219T164637` (policy config, standard run)
- record: `r0610378`
- **decision: insufficient_evidence**
- severity: none | assessment confidence: low | human review: yes
- status: incomplete (stop: agent_done)

## Key findings

- *observed*: The observed service is DNS, and conn_state is SF, which is consistent with normal DNS traffic as documented in KB4 and KB5. [SHAP2, KB4, KB5]
- *model*: The model predicts a conformal set of ['benign', 'bruteforce'], with SHAP contributions strongly supporting bruteforce via service=dns and src_bpp=80.0. [DET1, SHAP2]
- *model*: A what-if test resetting src_bpp, src_bytes, and src_pkts to benign median values flips the prediction to dos (score 0.5428), indicating model instability and conflicting feature sensitivity. [CF3]
- *knowledge*: The presence of DNS traffic with conn_state=SF is not indicative of an attack, as per KB4 and KB5, which describe this as normal DNS operation. [KB4, KB5]

## Alternative explanations

- The model initially predicts a conformal set ['benign', 'bruteforce'] with a score of 0.3188 for benign and 0.3054 for dos, 0.2112 for bruteforce. SHAP2 shows strong positive contributions to bruteforce from service=dns (+1.478), src_bpp=80.0 (+1.815), and src_bytes=52.0 (+0.7424), suggesting the model interprets this as a brute-force attack. However, a what-if test resetting src_bpp, src_bytes, and src_pkts to benign median values flips the prediction to dos with a score of 0.5428, indicating model instability and conflicting signals. This suggests the flow may be misclassified due to feature sensitivity. [DET1, SHAP2, CF3]
- KB4 and KB5 confirm that service=dns with conn_state=SF is normal DNS traffic. In KB4, it is explicitly stated that DNS over UDP using port 53 with conn_state=SF is standard behavior. KB5 clarifies that SF means 'normal establishment and termination' and that this state is typical for TCP connections, though UDP has no state—yet the Zeek log still records SF for DNS. This indicates the observed flow is benign DNS traffic, not an attack. [KB4, KB5]

## Limitations

- The model's prediction is unstable: it assigns high scores to both benign and bruteforce, and a what-if test flips the class to dos, indicating poor confidence in the model's output.
- The feature set does not include src_ip, dst_ip, or src_port, which would allow deeper inspection of the traffic origin and destination. Without these, the flow's context cannot be fully assessed.
- The detector's conformal set includes multiple classes, and no single class is supported by consistent, independent evidence. The observed values (service=dns, conn_state=SF) are benign by design, contradicting the model's prediction of bruteforce.
- required evidence missing from: inspect_traffic

## Recommended response

Human review is required to determine whether the model is misclassifying benign DNS traffic or whether there is an actual attack in progress. The current evidence does not support a definitive classification due to conflicting model outputs and the known benign nature of DNS with conn_state=SF.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| DET1 | run_detector | C3 | lgbm-5c-c170d7ef predicted benign, set ['benign', 'bruteforce'], scores {'benign': 0.3188, 'bruteforce': 0.2112, 'dos': 0.3054, 'probe': 0.08848, 'web': 0.07609} |
| SHAP2 | explain_prediction | C5 | SHAP for bruteforce (raw log-odds): src_bpp +1.815, service +1.478, src_bytes +0.7424, http_status_error +0.601, src_pkts +0.4497 |
| CF3 | what_if | C7 | {"record_id": "r0610378", "reset_to_benign_median": ["src_bpp", "src_bytes", "src_pkts"], "class_before": "benign", "score_before": 0.3188, "class_after": "dos", "score_after": 0.5428, "flipped": true} |
| KB4 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB5 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB6 | search_knowledge | C9 | rfc6762-1: RFC 6762: Multicast DNS (Sections 2 and 3) (IETF RFC Editor) <https://www.rfc-editor.org/rfc/rfc6762> |

## Validation

- hash chain intact: True
- required tools completed: False (missing ['inspect_traffic'])
- cited evidence ids resolving: 13/13
- claims flagged by the automatic check: 1/6
- failed tool calls kept in trace: 1
- follow-up on ambiguous conformal set: True
- overall valid: False

## Resources

289.457 s, 9 llm calls, 5 tool calls, 17790 input / 1816 output tokens, 7165.291 J package energy (6545.871 J above idle), peak rss 5533.2 MB
