# Incident report: fresh10

- investigation: `fresh10-lean-20261219T140706` (lean config, standard run)
- record: `r0444056`
- **decision: insufficient_evidence**
- severity: none | assessment confidence: low | human review: yes
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed connection state is SF, which is a normal state for a TCP connection, as documented in KB4. [OBS1, KB4]
- *observed*: The service is SSH, which is a common and benign service, and its presence is not indicative of an attack. [OBS1, SHAP3, KB4]
- *model*: The model predicts 'bruteforce' with a score of 1.0, but the SHAP contributions show that service=ssh is the primary driver, which is not a sign of an attack. [DET2, SHAP3]
- *model*: The model's prediction of 'bruteforce' is inconsistent with the benign nature of SSH and the normal traffic pattern, as supported by KB4 and KB5. [DET2, SHAP3, KB4, KB5]
- *knowledge*: The attack technique described in KB6 (Slowloris) involves incomplete HTTP requests and does not apply to this SSH connection with normal TCP behavior. [KB6]

## Alternative explanations

- The connection state SF and service=ssh are consistent with a normal SSH session. Zeek documentation confirms that SF indicates a standard connection establishment and termination, and that SSH is a benign service. The absence of errors or anomalies in the traffic (e.g., http_status_error=0) supports this interpretation. [OBS1, KB4, KB5]
- The model predicts 'bruteforce' with a score of 1.0, driven primarily by service=ssh (+5.985) and src_bpp=169.9 (+1.913). However, SSH is a common benign service, and the SHAP contribution of service=ssh is not indicative of an attack. KB6 describes Slowloris as an attack that uses incomplete HTTP requests, which does not apply here as this is a TCP SSH session with normal byte counts and no HTTP headers. This suggests the model may be misclassifying a benign flow. [DET2, SHAP3, KB6]

## Limitations

- The detector's prediction of 'bruteforce' is not supported by any abnormal traffic features; the primary feature (service=ssh) is benign and common.
- The model may be overfitting or misclassifying benign SSH connections due to the presence of SSH in the training data.
- No HTTP headers or error codes are present, which would be expected in a probing or brute-force attack on a web service.

## Recommended response

The flow record shows normal SSH activity with no signs of attack. The model's prediction of 'bruteforce' is not justified by the observed features. A human review is required to validate whether the model is correctly trained or whether this is a false positive due to data overlap or mislabeling.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r0444056: 13 features; off-benign: service=ssh, dst_port=22 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted bruteforce, set ['bruteforce'], scores {'benign': 1.421e-05, 'bruteforce': 1.0, 'dos': 1.281e-05, 'probe': 5.289e-06, 'web': 8.883e-07} |
| SHAP3 | explain_prediction | C7 | SHAP for bruteforce (raw log-odds): service +5.985, src_bpp +1.913, http_status_error +0.8067, src_bytes +0.7483, dst_port +0.6477 |
| KB4 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB6 | search_knowledge | C9 | imperva-slowloris-1: What is Slowloris? \| Examples & Mitigation Techniques (Imperva Learning Center) <https://www.imperva.com/learn/ddos/slowloris/> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 18/18
- claims flagged by the automatic check: 0/7
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

173.873 s, 6 llm calls, 4 tool calls, 9330 input / 1089 output tokens, 4301.584 J package energy (3866.555 J above idle), peak rss 4604.2 MB
