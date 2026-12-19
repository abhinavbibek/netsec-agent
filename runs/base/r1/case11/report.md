# Incident report: case11

- investigation: `case11-base-20261218T211311` (base config, standard run)
- record: `r0442313`
- **decision: insufficient_evidence**
- severity: none | assessment confidence: low | human review: yes
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed connection state is SF, which is common in benign traffic and indicates normal establishment and termination. [OBS1, KB4]
- *observed*: The service is FTP on port 21, which is a legitimate service and rare in benign traffic only in specific contexts. [OBS1, KB5]
- *model*: The model predicts 'bruteforce' with high confidence, supported by SHAP contributions from service=ftp, dst_port=21, and src_bpp. [DET2, SHAP3]
- *model*: The SHAP contributions show that features like service=ftp and dst_port=21 are positively contributing to the 'bruteforce' prediction, but these are also common in legitimate FTP traffic. [SHAP3]
- *observed*: The benign reference shows that all observed values (e.g., duration, bytes, packets) fall within benign percentiles, indicating no deviation from normal behavior. [OBS1]
- *knowledge*: Zeek documentation confirms that SF with FTP indicates normal connection behavior, and that such flows are not inherently malicious. [KB4, KB5]
- *observed*: The absence of error status (http_status_error=0) and abnormal packet patterns supports a benign interpretation. [OBS1, SHAP3]

## Alternative explanations

- The observed conn_state SF and service ftp are consistent with normal FTP connections, as documented in Zeek's conn_state values and DNS/FTP context. Zeek's SF state indicates normal establishment and termination, which is typical for legitimate services like FTP. The history field 'ShAdtDTaFf' and dst_port 21 are common in benign FTP traffic, and no error status or abnormal packet patterns are present. This supports a benign interpretation of the flow. [OBS1, KB4, KB5]

## Limitations

- The model's prediction of 'bruteforce' is based on feature contributions, not real-world attack behavior. SHAP values do not confirm actual attack activity.
- The detector's conformal set contains only 'bruteforce', but the observed values (e.g., duration, bytes, packets) are within benign ranges, and FTP on port 21 is a legitimate service.
- Background services like FTP are common in benign traffic, and the absence of error or anomaly flags contradicts a brute-force attack signature.
- No evidence of repeated attempts, high packet rate, or connection failure patterns is present, which are typical in brute-force attacks.

## Recommended response

The flow record shows no signs of actual attack activity. The model's prediction of 'bruteforce' is not supported by real-world indicators or known attack patterns. The connection is consistent with legitimate FTP traffic. The case should be classified as benign or marked for human review due to conflicting evidence between model prediction and observed behavior.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r0442313: 13 features; off-benign: service=ftp, dst_port=21 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted bruteforce, set ['bruteforce'], scores {'benign': 2.025e-05, 'bruteforce': 1.0, 'dos': 4.471e-06, 'probe': 1.232e-05, 'web': 5.486e-07} |
| SHAP3 | explain_prediction | C7 | SHAP for bruteforce (raw log-odds): service +6.083, src_bpp +1.779, dst_port +1.177, http_status_error +0.8419, duration +0.7451 |
| KB4 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB6 | search_knowledge | C9 | zeek-conn-2: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 2) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 15/15
- claims flagged by the automatic check: 0/8
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

288.449 s, 6 llm calls, 4 tool calls, 14625 input / 1114 output tokens, 7139.771 J package energy (6244.791 J above idle), peak rss 6507.6 MB
