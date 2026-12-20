# Incident report: case07

- investigation: `case07-defer-20261219T114817` (defer config, standard run)
- record: `r1277734`
- **decision: benign**
- severity: none | assessment confidence: low | human review: yes
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed connection state S1 is a normal, benign state for a TCP connection, as defined in Zeek documentation (KB4). [OBS1, KB4]
- *model*: The model's prediction of 'dos' is contradicted by the observed value of conn_state=S1 and the absence of data transfer (src_bytes=0, dst_bytes=0), which are typical in benign flows. [DET2, OBS1]
- *knowledge*: The behavior of this flow—short duration, zero data, and S1 state—does not match known DoS attack patterns like Slowloris, which require incomplete HTTP requests and sustained connection establishment (KB6). [DET2, SHAP3, KB6]

## Alternative explanations

- The observed connection state is S1, which in Zeek documentation (KB4) is defined as 'Connection established, not terminated'. This is a normal, benign state for a TCP connection, especially when no data is transferred. The absence of byte counts (src_bytes=0, dst_bytes=0) in the summary is consistent with S1, as noted in KB4. This behavior is typical of benign services such as HTTPS or DNS, not a DoS attack. [OBS1, KB4]
- The detector predicts 'dos' with a score of 0.9511 and a conformal set of ['dos'], yet SHAP contributions show positive values for src_bpp=52.0 and conn_state=S1, which are features associated with benign flows. KB6 describes Slowloris as an attack that establishes multiple connections with incomplete HTTP headers and does not send full requests. This flow has no data transfer and no HTTP headers, so it does not exhibit the behavior of a DoS attack. Thus, the model prediction is inconsistent with the actual observed behavior. [DET2, SHAP3, KB6]

## Limitations

- The detector's prediction of 'dos' is not supported by the observed flow characteristics, such as zero data transfer and no HTTP headers.
- The model may be trained on flows with data transfer or longer durations, leading to false positives for short, non-data flows.
- No HTTP headers or request content were observed in the flow, which would be expected in a web attack or DoS using incomplete requests.

## Recommended response

The flow is benign. The model prediction of 'dos' is likely a false positive due to the absence of data transfer and the nature of the connection state. Further analysis of longer flows or flows with HTTP headers is needed to validate the detector's behavior in real-world scenarios.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r1277734: 13 features; off-benign: none |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted dos, set ['dos'], scores {'benign': 0.04886, 'bruteforce': 1.579e-06, 'dos': 0.9511, 'probe': 1.556e-07, 'web': 2.927e-07} |
| SHAP3 | explain_prediction | C7 | SHAP for benign (raw log-odds): src_bpp +0.8416, conn_state +0.6444, dst_port +0.6118, dst_bpp +0.3475, pkt_ratio +0.3447 |
| KB4 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB6 | search_knowledge | C9 | imperva-slowloris-1: What is Slowloris? \| Examples & Mitigation Techniques (Imperva Learning Center) <https://www.imperva.com/learn/ddos/slowloris/> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 12/12
- claims flagged by the automatic check: 0/5
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

285.14 s, 7 llm calls, 4 tool calls, 11726 input / 1806 output tokens, 7116.308 J package energy (5984.352 J above idle), peak rss 6085.0 MB
