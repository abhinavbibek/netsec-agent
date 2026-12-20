# Incident report: fresh15

- investigation: `fresh15-lean-20261219T143635` (lean config, standard run)
- record: `r0666771`
- **decision: attack**, suspected class **web**
- severity: low | assessment confidence: medium | human review: yes
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed behavior shows an HTTP status error of 1, which is above the benign p95 (median 0.0), and is a key indicator of web attack activity. [OBS1, SHAP3]
- *model*: The model predicts the class 'web' with a score of 1.0, and the conformal set contains only 'web', indicating a strong prediction of a web attack. [DET2, SHAP3]
- *model*: The SHAP values show that http_status_error=1 contributes +5.04 to the web class, which is the largest contribution, indicating it is a primary driver of the prediction. [SHAP3]
- *knowledge*: The connection state SF is consistent with normal TCP connection behavior and is not indicative of an attack, as documented in KB4 and KB5. [OBS1, KB4, KB5]
- *knowledge*: The presence of an HTTP status error in a TCP flow with service=http may suggest a web attack, such as Slowloris, as described in KB6, but only if incomplete requests are sent—this flow does not show such behavior. [OBS1, KB6]

## Alternative explanations

- The connection state SF and HTTP status error=1 may reflect a benign DNS query, as DNS over UDP uses SF state and does not involve HTTP. KB5 notes that UDP has no concept of state, and SF is used in TCP contexts only, suggesting this flow might be a DNS lookup rather than a web attack. [OBS1, KB5]
- The SHAP contribution of +5.04 for http_status_error=1 is strong, and KB6 describes Slowloris as using incomplete HTTP requests to exhaust server resources. This suggests a web attack, but only if the requests are incomplete and persistent—this flow does not show such behavior, and the observed values are not sufficient to confirm the attack technique. [SHAP3, KB6]

## Limitations

- The flow does not contain any observed incomplete HTTP headers or sustained connection attempts, which are hallmarks of Slowloris or similar attacks. Without such features, the SHAP contribution of http_status_error=1 may not reflect an attack but a benign error (e.g., server misconfiguration).
- The model's prediction of 'web' is based on a single feature (http_status_error), and the benign class has a very low score (1.553e-07), but no other features show strong deviation from benign behavior (e.g., duration, bytes, packets).
- KB5 clarifies that UDP has no state concept, and SF is a TCP-specific state, so the presence of SF in a TCP flow is normal, but does not rule out a web service interaction being attacked.

## Recommended response

The flow shows signs of a web attack due to an HTTP status error, but the evidence is insufficient to confirm the attack technique (e.g., Slowloris). The benign alternative—such as a DNS lookup—is plausible given the service and state. A human review is required to verify whether the error is due to a legitimate service interaction or an actual attack.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r0666771: 13 features; off-benign: http_status_error=1 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted web, set ['web'], scores {'benign': 1.553e-07, 'bruteforce': 3.237e-09, 'dos': 1.952e-07, 'probe': 6.875e-09, 'web': 1.0} |
| SHAP3 | explain_prediction | C7 | SHAP for web (raw log-odds): http_status_error +5.04, files_total_bytes +2.073, src_bpp +1.547, byte_ratio +0.7592, src_bytes +0.6736 |
| KB4 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB6 | search_knowledge | C9 | imperva-slowloris-1: What is Slowloris? \| Examples & Mitigation Techniques (Imperva Learning Center) <https://www.imperva.com/learn/ddos/slowloris/> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 14/14
- claims flagged by the automatic check: 0/7
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

160.106 s, 6 llm calls, 4 tool calls, 9416 input / 1144 output tokens, 3970.167 J package energy (3618.762 J above idle), peak rss 6310.1 MB
