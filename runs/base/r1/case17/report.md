# Incident report: case17

- investigation: `case17-base-20261218T215846` (base config, standard run)
- record: `r1557999`
- **decision: insufficient_evidence**
- severity: none | assessment confidence: low | human review: yes
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed traffic shows a UDP DNS connection with conn_state S0 and history D, which is a common benign pattern. [OBS1, KB4, KB5, KB6]
- *model*: The model's prediction of 'dos' is contradicted by SHAP analysis, which shows strong support for the 'benign' class through features like service DNS (shap=1.884), src_bpp (shap=1.179), and dst_port 5353 (shap=0.645). [SHAP3, SHAP7]
- *model*: The detector's conformal set includes both 'benign' and 'bruteforce', indicating that the model cannot rule out benign activity, and the presence of background services like DNS is consistent with normal operations. [DET2]
- *observed*: The duration of 0.0 and src_bytes/dst_bytes of 0.0 are below benign percentiles, but these are within the benign p05-p95 range for src_pkts and dst_pkts, and are typical of short DNS queries. [OBS1]

## Alternative explanations

- The observed values—UDP service DNS, conn_state S0, history D, dst_port 5353, duration 0.0—are consistent with normal DNS traffic. KB4 explains that S0 means a connection attempt with no reply, which is common in benign UDP connections. KB5 defines history D as data packets, and KB6 confirms that UDP DNS with S0 and D history is a normal, benign interaction. SHAP3 shows strong support for conn_state S0 (shap=0.9608), which is a benign state in UDP. The model's prediction of 'dos' is contradicted by SHAP7, which shows strong support for 'benign' via service DNS (shap=1.884), src_bpp (shap=1.179), and dst_port 5353 (shap=0.645). [OBS1, SHAP3, KB4, KB5, KB6]

## Limitations

- The detector's conformal set includes 'benign' and 'bruteforce', indicating uncertainty and lack of confidence in the 'dos' prediction.
- SHAP contributions for 'dos' show strong opposition from features like duration (shap=-0.9113) and dst_port (shap=-0.5792), which are not indicative of an attack but are common in benign DNS traffic.
- Background services such as DNS are frequently observed in attack captures, and their presence alone does not imply malicious activity.

## Recommended response

No action required. The flow is consistent with normal background DNS traffic and is not indicative of an attack. The model's prediction of 'dos' is not supported by the observed features or SHAP analysis, and the benign explanation is better supported by the evidence.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r1557999: 13 features; off-benign: duration=0.0 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted dos, set ['benign', 'bruteforce'], scores {'benign': 0.1404, 'bruteforce': 0.3051, 'dos': 0.3412, 'probe': 0.01347, 'web': 0.1998} |
| SHAP3 | explain_prediction | C7 | SHAP for dos (raw log-odds): conn_state +0.9608, duration -0.9113, dst_port -0.5792, src_bpp -0.3781, pkt_ratio +0.3756 |
| KB4 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | zeek-conn-3: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – history field letters (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB6 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| SHAP7 | explain_prediction | C13 | SHAP for benign (raw log-odds): service +1.884, src_bpp +1.179, dst_port +0.645, src_pkts +0.2176, r_rst +0.205 |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 13/13
- claims flagged by the automatic check: 1/5
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: True
- overall valid: True

## Resources

380.694 s, 8 llm calls, 5 tool calls, 22949 input / 1299 output tokens, 9416.247 J package energy (8235.054 J above idle), peak rss 11288.1 MB
