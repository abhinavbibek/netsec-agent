# Incident report: case13

- investigation: `case13-base-20261219T014417` (base config, standard run)
- record: `r1719376`
- **decision: attack**, suspected class **web**
- severity: medium | assessment confidence: medium | human review: no
- status: complete (stop: agent_done)

## Key findings

- *observed*: The flow record shows a TCP connection with a duration of 212.0 seconds, which exceeds the 95.7th percentile of benign flows (OBS1). This is a significant deviation from typical benign behavior, where the median duration is 16.52 seconds. [OBS1]
- *model*: The detector predicts the class as 'web' with a score of 0.945, and the conformal set contains only 'web' (DET2). This indicates a high model confidence in a web-based attack, with negligible scores for benign (0.0001311) and other attack types. [DET2]
- *model*: SHAP contributions show that features such as duration (SHAP: 1.724), src_bpp (SHAP: 1.683), and conn_state (SHAP: 1.152) strongly support the 'web' class. These features are consistent with web attack patterns, though the presence of 'OTH' conn_state (KB4) introduces ambiguity about whether this is a legitimate or anomalous connection. [SHAP3, KB4]
- *knowledge*: The Zeek documentation (KB4) defines 'OTH' as 'No SYN seen, just midstream traffic', which may reflect a partial or non-standard connection. This could be a benign service or a misconfigured application, rather than a direct attack. [KB4]
- *observed*: The presence of a connection to port 443 (OBS1) suggests a web service interaction, which is common in both benign and malicious traffic. However, the absence of HTTP error codes (http_status_error = 0) in OBS1 and the lack of any RST or error flags in SHAP3 suggest a stable, non-error-prone session, which is more typical of benign activity. [OBS1, SHAP3]
- *knowledge*: The model's prediction is not contradicted by any other class in the conformal set (DET2), and the high score for 'web' is consistent with the observed features. However, the 'OTH' conn_state (KB4) and the absence of SYN in the connection history (KB4) suggest a connection that may not be fully established or standard, which could be a limitation in interpreting the attack intent. [DET2, KB4]

## Alternative explanations

- The observed conn_state value 'OTH' in OBS1 corresponds to 'No SYN seen, just midstream traffic' as defined in KB4, which may indicate a partial or non-standard connection. This could represent a benign service (e.g., a background process or misconfigured application) rather than an attack, especially since such connections are common in normal network operations. [OBS1, KB4]

## Limitations

- The 'OTH' conn_state (KB4) is not a standard connection state and may represent a benign partial connection or a misconfigured service, which could lead to false positives in web attack detection.
- The model does not include any features related to HTTP request/response content or payload, which would provide stronger evidence of a web attack (e.g., brute-force or script injection).

## Recommended response

The flow record is classified as a web attack based on the detector's high confidence score and supporting SHAP contributions. However, the presence of non-standard connection state and absence of error indicators suggest a need for further context. The decision is supported by model and observed values but is limited by the lack of payload-level analysis and the ambiguity of the conn_state value.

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
- cited evidence ids resolving: 11/11
- claims flagged by the automatic check: 0/7
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

323.648 s, 6 llm calls, 4 tool calls, 14548 input / 1217 output tokens, 8029.387 J package energy (7347.777 J above idle), peak rss 4780.7 MB
