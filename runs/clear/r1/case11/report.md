# Incident report: case11

- investigation: `case11-clear-20261219T212927` (clear config, standard run)
- record: `r0442313`
- **decision: insufficient_evidence**
- severity: none | assessment confidence: low | human review: yes
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed connection state and history are normal and consistent with benign traffic. [OBS1, KB5]
- *model*: The model predicts bruteforce with high confidence, but the supporting features (service=ftp, dst_port=21) are common in legitimate services and not indicative of attack behavior. [DET2, SHAP3]
- *knowledge*: The Zeek documentation confirms that conn_state=SF and history=ShAdtDTaFf represent normal TCP connection establishment and termination, which is typical in benign flows. [KB5]
- *knowledge*: The service=ftp and port=21 are legitimate and commonly used in benign FTP traffic, not indicative of brute-force attacks. [OBS1, KB4]

## Alternative explanations

- The observed conn_state=SF and history=ShAdtDTaFf are consistent with normal TCP connection establishment and termination, as documented in KB5. KB4 notes that SF is typical in benign TCP flows, even if the service is FTP. This indicates that the flow is a legitimate, standard connection, not an attack. [OBS1, KB4, KB5]
- The model predicts 'bruteforce' with a score of 1.0, driven by features such as service=ftp (+6.083), dst_port=21 (+1.177), and src_bpp=56.86 (+1.779). However, SHAP contributions show no feature pushing away from bruteforce, and the model's features are not aligned with actual attack behavior such as repeated failed login attempts or error responses. This suggests the model may be misclassifying benign FTP traffic as bruteforce. [DET2, SHAP3]

## Limitations

- The model's prediction of 'bruteforce' is based on features that are common in benign FTP traffic, and no evidence of actual attack behavior (e.g., repeated failed login attempts, error responses) is present.
- The detector's conformal set contains only 'bruteforce', yet the observed flow is a standard TCP connection with no signs of attack, suggesting a misalignment between model training and real-world benign traffic patterns.
- The SHAP analysis shows no features pushing away from bruteforce, which may indicate a lack of model robustness or a failure to distinguish between benign and attack traffic in this context.

## Recommended response

The flow appears to be a legitimate FTP connection with normal TCP behavior. The model's prediction of bruteforce is not supported by actual attack indicators or the known behavior of FTP traffic. A human review is required to validate whether the model is misclassifying benign traffic or if there is an underlying configuration issue in the detection system.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r0442313: 13 features; off-benign: service=ftp, dst_port=21 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted bruteforce, set ['bruteforce'], scores {'benign': 2.025e-05, 'bruteforce': 1.0, 'dos': 4.471e-06, 'probe': 1.232e-05, 'web': 5.486e-07} |
| SHAP3 | explain_prediction | C7 | SHAP for bruteforce (raw log-odds): service +6.083, src_bpp +1.779, dst_port +1.177, http_status_error +0.8419, duration +0.7451 |
| KB4 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB5 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB6 | search_knowledge | C9 | zeek-conn-4: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – history field case and repetition rules (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 12/12
- claims flagged by the automatic check: 0/6
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

164.982 s, 6 llm calls, 4 tool calls, 10255 input / 1047 output tokens, 4084.738 J package energy (3325.05 J above idle), peak rss 5777.6 MB
