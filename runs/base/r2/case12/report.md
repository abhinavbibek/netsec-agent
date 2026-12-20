# Incident report: case12

- investigation: `case12-base-20261219T013609` (base config, standard run)
- record: `r1722260`
- **decision: insufficient_evidence**
- severity: none | assessment confidence: low | human review: yes
- status: complete (stop: agent_done)

## Key findings

- *observed*: The flow record shows typical benign HTTP traffic characteristics. [OBS1, KB4]
- *model*: The model predicts a 'web' class with a score of 0.9981, but this is not conclusive evidence of an attack. [DET2, SHAP3]
- *model*: SHAP contributions show strong support from features like src_bpp and is_GET_mthd, which are common in normal web traffic, and opposition from http_status_error (value 0), which is consistent with benign behavior. [SHAP3]
- *observed*: The duration (37.47 seconds) and packet counts (src_pkts=30, dst_pkts=23) are within the benign percentile range (p05-p95), indicating no anomalous duration or volume. [OBS1]
- *observed*: The absence of HTTP status errors (value 0) and the presence of normal HTTP headers support a benign web service interaction. [OBS1, SHAP3]
- *knowledge*: The Zeek documentation confirms that 'SF' conn_state indicates normal establishment and termination, which is typical of benign web connections, not an attack. [KB4]
- *knowledge*: The KB6 passage notes that in UDP, 'SF' means normal establishment and termination, reinforcing that this is a benign state, not indicative of an attack. [KB6]
- *knowledge*: The KB5 passage describes Slowloris as an attack that uses incomplete HTTP requests to keep connections open, but this flow shows no such behavior (e.g., no partial requests or sustained open connections), and the observed values do not match the attack profile. [KB5]

## Alternative explanations

- The observed conn_state value 'SF' and service 'http' are consistent with normal HTTP connection establishment and termination, as documented in Zeek's conn_state values and UDP connection handling. This behavior is typical of benign web traffic, especially when both parties exchange data (history: 'ShADTadtfF') and no errors occur. The presence of HTTP headers and GET methods supports normal web service interaction. [OBS1, KB4, KB6]

## Limitations

- The model's prediction of 'web' class is not sufficient to confirm an attack, as the benign explanation is strongly supported by observed values and knowledge.
- The detector's conformal set contains only 'web', but this class includes both benign and malicious web traffic; without additional evidence of malicious intent (e.g., high packet ratio, abnormal byte counts, or error rates), the classification cannot be trusted as an attack.
- The SHAP contributions show support for normal web features, but SHAP values do not represent real-world causality and cannot confirm an attack mechanism.

## Recommended response

The evidence is insufficient to confirm an attack. The observed behavior and knowledge sources support a benign interpretation of this HTTP flow. A human review is required to assess whether this flow is part of a larger attack pattern or a legitimate service interaction.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r1722260: 13 features; off-benign: none |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted web, set ['web'], scores {'benign': 0.00171, 'bruteforce': 1.098e-06, 'dos': 7.264e-05, 'probe': 6.703e-05, 'web': 0.9981} |
| SHAP3 | explain_prediction | C7 | SHAP for web (raw log-odds): src_bpp +2.964, r_data +1.191, is_GET_mthd +1.189, http_status_error -1.019, http_trans_depth +0.7209 |
| KB4 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | imperva-slowloris-1: What is Slowloris? \| Examples & Mitigation Techniques (Imperva Learning Center) <https://www.imperva.com/learn/ddos/slowloris/> |
| KB6 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 14/14
- claims flagged by the automatic check: 0/9
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

287.555 s, 6 llm calls, 4 tool calls, 14523 input / 1142 output tokens, 7116.695 J package energy (6523.563 J above idle), peak rss 9399.8 MB
