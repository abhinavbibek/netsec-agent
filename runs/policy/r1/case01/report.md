# Incident report: case01

- investigation: `case01-policy-20261219T154113` (policy config, standard run)
- record: `r1595575`
- **decision: benign**
- severity: none | assessment confidence: high | human review: no
- status: complete (stop: agent_done)

## Key findings

- *model*: The detector predicts benign with high confidence (score 1.0) and a conformal set containing only benign (DET1). [DET1]
- *observed*: The observed connection state is SF, which in Zeek corresponds to normal establishment and termination of a TCP connection (KB4), and is consistent with legitimate HTTP traffic. [OBS2, KB4]
- *observed*: The flow uses standard HTTP service on port 80 (OBS2), with normal byte and packet counts, and no errors (http_status_error=0), indicating no anomalous behavior. [OBS2]
- *model*: SHAP analysis shows strong contributions from benign-related features such as http_trans_depth=20 (+4.745), dst_bpp=1708.0 (+1.54), and files_total_bytes=10290.0 (+1.148), which are consistent with normal web traffic and support the benign classification. [SHAP3]
- *knowledge*: KB5 clarifies that SF in TCP is a normal connection state, and that UDP lacks state, so the presence of SF in a TCP connection is not an indicator of an attack. [KB5]
- *knowledge*: KB6 describes Slowloris as an attack that uses incomplete HTTP requests to exhaust server resources, but this would typically show abnormal connection states or high packet ratios, which are not observed here (OBS2 shows normal pkt_ratio=2.076). [KB6, OBS2]

## Alternative explanations

- The connection state SF and service HTTP are consistent with normal web traffic, but KB5 notes that UDP has no concept of state, and SF in TCP is normal. This suggests that the flow could be part of a benign service like DNS or HTTP, which may be misclassified if state is interpreted incorrectly in non-TCP contexts. However, the service is explicitly HTTP, and the flow is not UDP, so this does not contradict benign. [OBS2, KB5]

## Limitations

- The connection state SF is shared with S1 in Zeek documentation, and without byte counts in the summary, it could be ambiguous. However, the presence of byte counts (src_bytes=45000.0, dst_bytes=1418000.0) in OBS2 confirms that this is a full connection, not a partial one like in Slowloris.
- The detector's conformal set is single-class, and no observation contradicts the benign classification. However, the absence of any error or anomaly in HTTP status or packet flow means that this flow is indistinguishable from normal benign traffic.

## Recommended response

No action required. The flow is consistent with normal HTTP traffic and shows no signs of attack.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| DET1 | run_detector | C5 | lgbm-5c-c170d7ef predicted benign, set ['benign'], scores {'benign': 1.0, 'bruteforce': 8.523e-07, 'dos': 2.765e-08, 'probe': 2.799e-09, 'web': 2.321e-07} |
| OBS2 | inspect_traffic | C7 | r1595575: 13 features; off-benign: none |
| SHAP3 | explain_prediction | C9 | SHAP for benign (raw log-odds): http_trans_depth +4.745, dst_bpp +1.54, files_total_bytes +1.148, byte_ratio +1.13, dst_bytes +0.5116 |
| KB4 | search_knowledge | C13 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C13 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB6 | search_knowledge | C13 | imperva-slowloris-1: What is Slowloris? \| Examples & Mitigation Techniques (Imperva Learning Center) <https://www.imperva.com/learn/ddos/slowloris/> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 10/10
- claims flagged by the automatic check: 0/7
- failed tool calls kept in trace: 1
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

188.365 s, 8 llm calls, 5 tool calls, 13664 input / 1135 output tokens, 4689.084 J package energy (4286.458 J above idle), peak rss 4633.7 MB
