# Incident report: case04

- investigation: `case04-lean-20261218T202355` (lean config, standard run)
- record: `r0963527`
- **decision: attack**, suspected class **dos**
- severity: medium | assessment confidence: medium | human review: no
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed connection state is REJ, which is not typical for a benign flow and is strongly associated with a rejected connection, as documented in KB4. [OBS1, KB4]
- *observed*: The destination port 123 is used for NTP, a common service, but its use in a short-lived, rejected TCP connection is atypical and may indicate an attack targeting time synchronization services, as noted in KB5. [OBS1, KB5]
- *model*: The model predicts 'dos' with a score of 1.0, and the benign class score is 1.766e-06, indicating a strong classification toward a denial-of-service attack, as shown in DET2. [DET2]
- *model*: SHAP analysis shows that conn_state=REJ and short duration (4.4e-05) contribute negatively to the benign class, indicating these features are strong indicators of an attack, as shown in SHAP3. [SHAP3]
- *knowledge*: The attack is interpreted as a DoS, consistent with the mechanism of Slowloris or similar attacks that establish many short-lived connections to exhaust resources, as described in KB6. [KB6]

## Alternative explanations

- The connection state REJ and destination port 123 (NTP) may indicate a legitimate service interaction, such as a client attempting to synchronize time with an NTP server. Zeek documentation confirms that conn_state=REJ is a rejected connection, and port 123 is typically used for NTP, which is a benign service. This suggests the flow could be a normal, albeit unusual, interaction with a time synchronization service. [OBS1, KB4, KB5]

## Limitations

- The flow has zero bytes sent (src_bytes=0.0, dst_bytes=0.0), which may indicate a one-way or incomplete connection, but this does not confirm the attack vector or intent. This could be a benign service interaction with minimal data exchange.
- The detector's conformal set contains only 'dos', but the observed features (e.g., REJ, port 123) are not uniquely tied to DoS; they could also be part of a legitimate NTP client interaction, as per KB4 and KB5.

## Recommended response

Monitor for additional flows with similar patterns, especially to port 123, and investigate whether the edge server is receiving NTP requests from multiple clients. If such patterns persist, escalate to a full DoS incident response.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r0963527: 13 features; off-benign: conn_state=REJ, dst_port=123, duration=4.4e-05, src_bpp=40.0 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted dos, set ['dos'], scores {'benign': 1.766e-06, 'bruteforce': 1.339e-07, 'dos': 1.0, 'probe': 2.544e-07, 'web': 2.92e-08} |
| SHAP3 | explain_prediction | C7 | SHAP for benign (raw log-odds): conn_state -0.8524, duration -0.5993, src_bpp -0.5088, dst_port +0.4346, dst_bpp -0.3227 |
| KB4 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB6 | search_knowledge | C9 | imperva-slowloris-1: What is Slowloris? \| Examples & Mitigation Techniques (Imperva Learning Center) <https://www.imperva.com/learn/ddos/slowloris/> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 10/10
- claims flagged by the automatic check: 0/6
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

147.272 s, 6 llm calls, 4 tool calls, 9476 input / 1015 output tokens, 3650.425 J package energy (3193.478 J above idle), peak rss 8992.5 MB
