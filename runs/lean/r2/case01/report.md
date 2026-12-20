# Incident report: case01

- investigation: `case01-lean-20261219T001756` (lean config, standard run)
- record: `r1595575`
- **decision: benign**
- severity: none | assessment confidence: high | human review: no
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed conn_state=SF is consistent with a normal TCP connection establishment and termination, as defined in Zeek documentation (KB4). [OBS1, KB4]
- *observed*: The service=http and dst_port=80 are standard for benign HTTP traffic, and no anomalous request patterns are present. [OBS1]
- *model*: The model predicts benign with a score of 1.0 and a conformal set of ['benign'], indicating no attack likelihood. [DET2]
- *model*: SHAP analysis shows strong contributions from benign-activating features such as http_trans_depth=20 (+4.745), dst_bpp=1708.0 (+1.54), and files_total_bytes=10290.0 (+1.148), with no significant contributions from attack indicators. [SHAP3]
- *observed*: The absence of attack indicators such as high packet rate, malformed headers, or abnormal duration supports the benign interpretation. [OBS1]
- *knowledge*: KB5 describes Slowloris as an attack that establishes multiple connections with incomplete headers, but this flow shows normal byte counts and duration, contradicting the attack pattern. [OBS1, KB5]
- *knowledge*: KB6 confirms that SF is a valid and expected state in TCP connections, and that UDP lacks state, reinforcing that SF in TCP is benign. [OBS1, KB6]

## Alternative explanations

- A connection state of SF with service=http could be part of a Slowloris attack, which establishes multiple connections and sends incomplete HTTP headers. However, this scenario requires high packet count, abnormal duration, or malformed headers, none of which are observed in this flow. The presence of normal byte counts and a finite duration contradicts the Slowloris pattern. [OBS1, KB5]
- The Zeek documentation notes that UDP has no concept of state, and SF is used in TCP flows. This implies that conn_state=SF is a valid and expected state in normal TCP connections, such as HTTP, and does not indicate an attack. This supports the benign interpretation. [OBS1, KB6]

## Limitations

- The detector's conformal set is ['benign'], but no attack class is ruled out by the model. However, the scores for bruteforce and web are extremely low (8.523e-07 and 2.321e-07), indicating negligible likelihood.
- The flow record is a single instance; a single benign flow does not prove the absence of attacks in the broader context, but no evidence supports an attack in this case.

## Recommended response

No action required. The flow is consistent with normal HTTP traffic and no attack indicators are present.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C7 | r1595575: 13 features; off-benign: none |
| DET2 | run_detector | C9 | lgbm-5c-c170d7ef predicted benign, set ['benign'], scores {'benign': 1.0, 'bruteforce': 8.523e-07, 'dos': 2.765e-08, 'probe': 2.799e-09, 'web': 2.321e-07} |
| SHAP3 | explain_prediction | C11 | SHAP for benign (raw log-odds): http_trans_depth +4.745, dst_bpp +1.54, files_total_bytes +1.148, byte_ratio +1.13, dst_bytes +0.5116 |
| KB4 | search_knowledge | C17 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C17 | imperva-slowloris-1: What is Slowloris? \| Examples & Mitigation Techniques (Imperva Learning Center) <https://www.imperva.com/learn/ddos/slowloris/> |
| KB6 | search_knowledge | C17 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 14/14
- claims flagged by the automatic check: 0/9
- failed tool calls kept in trace: 2
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

228.235 s, 10 llm calls, 6 tool calls, 17983 input / 1497 output tokens, 5650.049 J package energy (4995.738 J above idle), peak rss 5285.8 MB
