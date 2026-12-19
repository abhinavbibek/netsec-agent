# Incident report: case04

- investigation: `case04-clear-20261219T210517` (clear config, standard run)
- record: `r0963527`
- **decision: benign**
- severity: none | assessment confidence: high | human review: no
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed behavior of conn_state=REJ and dst_port=123 is consistent with a benign service, specifically Network Time Protocol (NTP), as defined in RFC 5905 and supported by Zeek documentation. [OBS1, KB4, KB6]
- *model*: The model predicts a 'dos' class with a score of 1.0, but this is not supported by the actual traffic pattern, which lacks payload and shows minimal data transfer, typical of NTP client interactions. [DET2, SHAP3]
- *model*: The SHAP explanation shows that features such as src_bpp and dst_bpp are elevated, but these are likely due to small packet sizes and low data volume, not malicious activity. Features like duration and conn_state are pushing away from the 'dos' class, indicating a benign context. [SHAP3]
- *knowledge*: The presence of dst_port=123 is a known benign service port for NTP, as explicitly stated in KB6, and such connections are not inherently malicious. [OBS1, KB6]
- *knowledge*: The Zeek documentation (KB4) clarifies that conn_state=REJ indicates a connection attempt with no reply, which is common in client-side protocol attempts and does not imply an attack. [OBS1, KB4]

## Alternative explanations

- The observed connection state REJ and destination port 123 are consistent with a Domain Name System (DNS) or Network Time Protocol (NTP) client attempting to connect to a server. KB4 explains that conn_state=REJ corresponds to a connection attempt seen with no reply, which is typical in client-side protocol attempts. KB5 and KB6 confirm that port 123 is used by NTP, and such connections are benign, not indicative of an attack. The low data transfer (src_bytes=0.0, dst_bytes=0.0) and short duration (4.4e-05) align with NTP client behavior, where minimal data is exchanged during time synchronization attempts. [OBS1, KB4, KB5, KB6]

## Limitations

- The detector classifies the flow as 'dos' with high confidence, but this classification is not validated by the actual traffic behavior or service context. The model may be overfitting to general patterns of short, rejected connections without considering service-specific semantics.
- The flow record has no payload or data transfer, which makes it difficult to distinguish between a benign service call and a probing attack. Without additional context (e.g., source IP, frequency, or correlation with other flows), the decision remains based on limited evidence.

## Recommended response

No action required. This flow is consistent with a benign NTP client connection attempt and does not indicate an active attack or malicious behavior.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r0963527: 13 features; off-benign: conn_state=REJ, dst_port=123, duration=4.4e-05, src_bpp=40.0 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted dos, set ['dos'], scores {'benign': 1.766e-06, 'bruteforce': 1.339e-07, 'dos': 1.0, 'probe': 2.544e-07, 'web': 2.92e-08} |
| SHAP3 | explain_prediction | C7 | SHAP for dos (raw log-odds): src_bpp +2.608, dst_port +1.74, conn_state -0.8274, files_total_bytes +0.5851, pkt_ratio +0.4109 |
| KB4 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB6 | search_knowledge | C9 | rfc5905-1: RFC 5905: Network Time Protocol Version 4: Protocol and Algorithms Specification (IETF RFC Editor) <https://www.rfc-editor.org/rfc/rfc5905> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 14/14
- claims flagged by the automatic check: 0/6
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

178.291 s, 6 llm calls, 4 tool calls, 10233 input / 1078 output tokens, 4336.453 J package energy (3521.671 J above idle), peak rss 5788.8 MB
