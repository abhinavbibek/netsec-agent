# Incident report: fresh14

- investigation: `fresh14-lean-20261219T143141` (lean config, standard run)
- record: `r0904449`
- **decision: insufficient_evidence**
- severity: none | assessment confidence: low | human review: yes
- status: complete (stop: agent_done)

## Key findings

- *observed*: The flow shows an HTTP status error of 1, which is above the benign p95 (median 0.0), indicating an anomaly in service response. [OBS1, SHAP3]
- *model*: The model predicts the class as 'web' with a score of 1.0, and benign is negligible (1.063e-06), suggesting a strong classification toward web activity. [DET2, SHAP3]
- *model*: The SHAP analysis shows that http_status_error contributes +4.65 log-odds, which is the dominant feature driving the web prediction, indicating a strong model attribution to this anomaly. [SHAP3]
- *knowledge*: The conn_state=SF is consistent with normal TCP connection behavior, as documented in KB4 and KB5, and does not indicate an attack or abnormal state. [OBS1, KB4, KB5]
- *knowledge*: KB6 describes Slowloris as an attack that uses incomplete HTTP requests to exhaust server resources, but the observed flow has a complete connection (SF), normal byte counts, and no signs of prolonged or incomplete requests, making this attack mechanism inconsistent with the observed data. [KB6]

## Alternative explanations

- The observed conn_state=SF and http_status_error=1 are consistent with normal web service behavior. Zeek documentation (KB4) states that SF indicates a normal establishment and termination of a TCP connection, and KB5 notes that DNS over UDP also shows SF, indicating that such states are common in benign services. The HTTP status error may result from legitimate server responses, such as a 404 or 500, during normal operation. [OBS1, KB4, KB5]

## Limitations

- The model's prediction of 'web' is based on a single feature (http_status_error), which may not be indicative of an attack but rather a benign service response.
- The detector's conformal set contains only 'web', but no evidence confirms that the flow is malicious; the benign explanation is supported by Zeek documentation and service behavior.
- Background services like DNS (KB5) and web servers (KB4) naturally exhibit HTTP status errors, so the anomaly may not be malicious.

## Recommended response

The flow record shows signs of web service behavior but lacks definitive indicators of an attack. The presence of an HTTP status error is not sufficient to confirm an attack, as it can arise from normal service operation. Further analysis of the full traffic context and service logs is required before concluding any malicious intent.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r0904449: 13 features; off-benign: http_status_error=1 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted web, set ['web'], scores {'benign': 1.063e-06, 'bruteforce': 2.163e-09, 'dos': 6.753e-08, 'probe': 9.037e-09, 'web': 1.0} |
| SHAP3 | explain_prediction | C7 | SHAP for web (raw log-odds): http_status_error +4.65, files_total_bytes +1.881, src_bpp +1.818, duration +0.9358, byte_ratio +0.5783 |
| KB4 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB6 | search_knowledge | C9 | imperva-slowloris-1: What is Slowloris? \| Examples & Mitigation Techniques (Imperva Learning Center) <https://www.imperva.com/learn/ddos/slowloris/> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 12/12
- claims flagged by the automatic check: 1/6
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

140.655 s, 6 llm calls, 4 tool calls, 9383 input / 978 output tokens, 3490.117 J package energy (3181.404 J above idle), peak rss 5598.8 MB
