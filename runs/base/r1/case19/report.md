# Incident report: case19

- investigation: `case19-base-20261218T221545` (base config, standard run)
- record: `r1419428`
- **decision: benign**
- severity: none | assessment confidence: high | human review: no
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed connection state is SF, which in Zeek indicates normal establishment and termination of a UDP connection, as documented in KB4 and KB5. [OBS1, KB4, KB5]
- *observed*: The service is DNS, operating on UDP port 53, which is a common benign service as shown in OBS1 and KB4. [OBS1, KB4]
- *model*: The model predicts 'benign' with a score of 0.3404, and SHAP contributions for 'benign' are strongly supported by features such as 'service' and 'dst_port', as shown in SHAP3. [DET2, SHAP3]
- *model*: The model's prediction of 'bruteforce' is not supported by real-world attack indicators; SHAP contributions for 'bruteforce' are driven by features like 'src_bpp' and 'src_bytes', which are within benign percentiles and not indicative of brute-force behavior, as shown in SHAP7. [DET2, SHAP7]
- *knowledge*: The presence of 'bruteforce' in the conformal set does not imply actual attack activity, as the observed values and SHAP contributions align with normal DNS traffic, as per KB4 and KB5. [DET2, KB4, KB5]
- *knowledge*: Background services like DNS are common in benign traffic and may appear in attack captures, but the observed values and model behavior here are consistent with normal operation. [OBS1, KB4]

## Alternative explanations

- The model assigns a score of 0.1752 to 'bruteforce' and shows SHAP contributions from features like 'src_bpp' and 'src_bytes' that are within benign percentiles. These features are not indicative of brute-force attacks, which typically involve high packet or byte volumes over time. The presence of 'bruteforce' in the conformal set does not imply actual attack behavior, as the model's feature contributions are consistent with benign DNS traffic. [DET2, SHAP7]

## Limitations

- The detector's conformal set includes 'bruteforce', which may indicate uncertainty in classification due to overlapping feature space, but SHAP analysis shows no actual support for brute-force behavior.
- The model's prediction is based on statistical patterns, not direct attack signatures; thus, absence of features like high packet rates or repeated queries does not rule out attack, but is not observed here.

## Recommended response

No action required; this flow is benign and consistent with normal DNS traffic.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r1419428: 13 features; off-benign: none |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted benign, set ['benign', 'bruteforce'], scores {'benign': 0.3404, 'bruteforce': 0.1752, 'dos': 0.2974, 'probe': 0.1218, 'web': 0.06511} |
| SHAP3 | explain_prediction | C7 | SHAP for benign (raw log-odds): service +1.472, dst_bpp +0.6317, http_status_error +0.5842, dst_port +0.5503, conn_state +0.329 |
| KB4 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB5 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB6 | search_knowledge | C9 | rfc6762-1: RFC 6762: Multicast DNS (Sections 2 and 3) (IETF RFC Editor) <https://www.rfc-editor.org/rfc/rfc6762> |
| SHAP7 | explain_prediction | C13 | SHAP for bruteforce (raw log-odds): src_bpp +1.65, service +1.434, src_bytes +0.6928, http_status_error +0.6004, conn_state +0.4416 |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 16/16
- claims flagged by the automatic check: 0/7
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: True
- overall valid: True

## Resources

419.205 s, 8 llm calls, 5 tool calls, 22414 input / 1198 output tokens, 10269.905 J package energy (8969.223 J above idle), peak rss 10982.3 MB
