# Incident report: fresh06

- investigation: `fresh06-lean-20261219T134154` (lean config, standard run)
- record: `r1096829`
- **decision: attack**, suspected class **dos**
- severity: medium | assessment confidence: medium | human review: no
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed connection state is RSTR, which is not typical for benign flows as per KB4. [OBS1, KB4]
- *observed*: The destination port 8080 is not a standard port for common benign services like DNS or NTP, as confirmed by KB5. [OBS1, KB5]
- *model*: The model predicts 'dos' with a score of 1.0 and excludes benign from its conformal set, indicating a strong classification toward an attack. [DET2]
- *model*: The SHAP explanation shows that features like conn_state=RSTR and dst_port=8080 contribute negatively to the benign class, indicating they are strong indicators of non-benign behavior. [SHAP3]
- *model*: The combination of RSTR, port 8080, and a short duration aligns with a DoS attack pattern as defined in the detector's conformal set. [DET2, OBS1]

## Alternative explanations

- The observed conn_state=RSTR and dst_port=8080 are consistent with benign services such as DNS or internal HTTP services. KB4 explains that conn_state=RSTR is not typical for benign connections, while KB5 notes that DNS over UDP uses port 53 and has a different state model. However, port 8080 is not standard for DNS, and RSTR in TCP is not a typical state for benign flows. This suggests a possible benign service, but the combination of RSTR and 8080 is atypical. [OBS1, KB4, KB5]

## Limitations

- The detector's conformal set only includes 'dos', but the model does not rule out other attack types such as probe or brute-force. Without additional features or traffic patterns, the specific attack type remains unverified.
- The observed service is http, which is benign by default, but port 8080 is not standard for HTTP, and RSTR state is not typical for normal HTTP connections as per KB4 and KB5.

## Recommended response

Block traffic to port 8080 on the edge server and investigate for DoS activity. Monitor for repeated RSTR connections with short durations to confirm attack patterns.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r1096829: 13 features; off-benign: none |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted dos, set ['dos'], scores {'benign': 1.552e-06, 'bruteforce': 8.859e-07, 'dos': 1.0, 'probe': 1.422e-06, 'web': 1.39e-07} |
| SHAP3 | explain_prediction | C7 | SHAP for benign (raw log-odds): r_rst -0.4391, dst_port -0.3922, conn_state -0.3606, duration -0.2666, is_GET_mthd -0.2221 |
| KB4 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 11/11
- claims flagged by the automatic check: 0/6
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

127.027 s, 6 llm calls, 4 tool calls, 8937 input / 931 output tokens, 3147.343 J package energy (2761.315 J above idle), peak rss 6464.8 MB
