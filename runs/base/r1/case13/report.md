# Incident report: case13

- investigation: `case13-base-20261218T212802` (base config, standard run)
- record: `r1719376`
- **decision: attack**, suspected class **web**
- severity: medium | assessment confidence: medium | human review: no
- status: complete (stop: agent_done)

## Key findings

- *observed*: The flow record shows an observed duration of 212.0 seconds, which exceeds the 95th percentile of benign flows (160.0 seconds) as reported in OBS1. This long duration is a significant deviation from typical benign traffic. [OBS1]
- *model*: The detector predicts the class as 'web' with a score of 94.5%, and the conformal set is ['web'], indicating high confidence in a web-based attack as per DET2. [DET2]
- *model*: SHAP contributions show that features such as duration (SHAP: 1.724), src_bpp (SHAP: 1.683), and conn_state (SHAP: 1.152) strongly support the 'web' class in SHAP3, indicating that these features are key drivers of the model's prediction. [SHAP3]
- *knowledge*: The Zeek conn_state 'OTH' is defined in KB4 as 'No SYN seen, just midstream traffic', which may reflect a partial connection and is not inherently malicious, suggesting a possible benign origin for the flow. [KB4]
- *knowledge*: The presence of a connection to port 443 (OBS1) and the absence of HTTP status errors (OBS1) aligns with web traffic, but the lack of SYN in KB4 implies that such flows may not be fully established, which could be a benign service behavior (e.g., DNS or MDNS) as noted in KB6. [OBS1, KB6]
- *model*: The model's prediction is not contradicted by any other class, and the benign class score is negligible (0.0001311), indicating no competing benign signal in DET2. [DET2]

## Alternative explanations

- The observed conn_state value 'OTH' in OBS1 corresponds to 'No SYN seen, just midstream traffic' as defined in KB4, which may indicate a partial or non-standard connection. This could represent a benign service (e.g., a background process) that does not follow standard TCP handshake patterns, such as DNS or MDNS, which are known to exhibit such behavior in Zeek logs (KB6). [OBS1, KB4]

## Limitations

- The conn_state 'OTH' in OBS1 may reflect a benign service such as DNS or MDNS, which are known to exhibit non-standard TCP handshakes (KB6), and thus the observed behavior could be a legitimate, non-malicious flow.
- The model's prediction is based on a single flow record, and the SHAP contributions do not establish causality between the features and actual malicious intent; they only show model behavior, not real-world cause (SHAP3).

## Recommended response

The flow is classified as a web attack due to the detector's high confidence and supporting features. However, the presence of a non-standard connection state and the possibility of benign services using port 443 suggest a need for further context. The decision is based on model output and feature contributions, but the underlying traffic may represent a legitimate service rather than an attack.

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

287.462 s, 6 llm calls, 4 tool calls, 14543 input / 1123 output tokens, 7114.211 J package energy (6222.294 J above idle), peak rss 8328.8 MB
