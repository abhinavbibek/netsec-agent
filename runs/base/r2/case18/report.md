# Incident report: case18

- investigation: `case18-base-20261219T022311` (base config, standard run)
- record: `r1561140`
- **decision: insufficient_evidence**
- severity: none | assessment confidence: low | human review: yes
- status: complete (stop: agent_done)

## Key findings

- *observed*: The flow is observed to use DNS service on port 53 with conn_state SF, which is common in benign traffic. [OBS1, KB4, KB5]
- *model*: The model predicts 'bruteforce' with a score of 0.3543 and 'benign' with a score of 0.2678, with both classes in the conformal set. [DET2, SHAP3, SHAP7]
- *model*: SHAP contributions show that both 'bruteforce' and 'benign' are supported by features such as DNS service and high byte ratios, indicating no clear distinction. [SHAP3, SHAP7]
- *knowledge*: KB4 and KB5 confirm that SF conn_state in DNS traffic represents normal, benign behavior, not an attack. [KB4, KB5]
- *knowledge*: The flow uses UDP port 53, not the mDNS port 5353, so it is not a mDNS probe as described in KB6. [OBS1, KB6]

## Alternative explanations

- The observed flow has service DNS, conn_state SF, and dst_port 53, which are standard for DNS traffic. SHAP contributions show support from DNS service and src_bpp, consistent with benign DNS operations. KB4 and KB5 confirm that SF conn_state in DNS traffic indicates normal establishment and termination, a benign behavior. This supports the interpretation that the flow is a legitimate DNS query, not an attack. [OBS1, SHAP3, KB4, KB5]
- The model assigns a score of 0.3543 to 'bruteforce' and 0.2678 to 'benign', with both classes in the conformal set. SHAP7 shows that 'benign' is supported by features like DNS service and byte_ratio, indicating that the model sees benign characteristics. KB6 describes mDNS queries over UDP port 5353, which are distinct from standard DNS, but the flow uses port 53, not 5353. This suggests the flow is not mDNS-based, reducing the likelihood of a probing attack. [DET2, SHAP7, KB6]

## Limitations

- The detector's conformal set includes both 'benign' and 'bruteforce', indicating uncertainty in classification.
- SHAP contributions do not clearly differentiate between attack and benign features, as both classes are supported by similar features.
- The model may be trained on a dataset where DNS traffic is mislabeled or includes benign flows that resemble attacks.
- No evidence of actual attack behavior (e.g., repeated failed attempts, high packet rate, or error codes) is present in the flow record.

## Recommended response

Further investigation is required to confirm whether the flow is a legitimate DNS query or part of a larger attack pattern. A deeper analysis of the full traffic stream and context (e.g., source IP, frequency, and volume) is needed before concluding any attack activity.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r1561140: 13 features; off-benign: none |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted bruteforce, set ['benign', 'bruteforce'], scores {'benign': 0.2678, 'bruteforce': 0.3543, 'dos': 0.2858, 'probe': 0.07838, 'web': 0.01375} |
| SHAP3 | explain_prediction | C7 | SHAP for bruteforce (raw log-odds): service +1.459, src_bpp +1.373, src_bytes +0.6533, http_status_error +0.5773, src_pkts +0.4451 |
| KB4 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB5 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB6 | search_knowledge | C9 | rfc6762-1: RFC 6762: Multicast DNS (Sections 2 and 3) (IETF RFC Editor) <https://www.rfc-editor.org/rfc/rfc6762> |
| SHAP7 | explain_prediction | C13 | SHAP for benign (raw log-odds): service +1.216, byte_ratio +0.6277, http_status_error +0.5308, dst_port +0.5192, dst_bpp +0.5018 |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 19/19
- claims flagged by the automatic check: 0/7
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: True
- overall valid: True

## Resources

363.685 s, 8 llm calls, 5 tool calls, 22528 input / 1272 output tokens, 8996.574 J package energy (8230.644 J above idle), peak rss 9542.9 MB
