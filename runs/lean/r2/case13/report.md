# Incident report: case13

- investigation: `case13-lean-20261219T014943` (lean config, standard run)
- record: `r1719376`
- **decision: insufficient_evidence**
- severity: none | assessment confidence: low | human review: yes
- status: complete (stop: agent_done)

## Key findings

- *observed*: The flow exhibits a prolonged duration of 212.0 seconds, which is above the benign p95 (median 16.52, pct 95.7), as observed in OBS1. [OBS1]
- *model*: The model predicts the flow as a web attack with a score of 0.945, and the conformal set is ['web'], as reported in DET2. [DET2]
- *model*: The SHAP analysis shows that duration (212.0) and src_bpp (60.22) contribute positively to the web prediction, with raw log-odds contributions of +1.724 and +1.683 respectively, as in SHAP3. [SHAP3]
- *knowledge*: The Zeek documentation in KB4 defines OTH as a half-open connection, such as when a SYN is sent without a SYN-ACK, which may indicate a benign or anomalous service interaction rather than an attack. [KB4]
- *knowledge*: KB5 clarifies that standard connection states like S1 and SF represent normal TCP connections, and that absence of byte counts in S1 indicates a benign, non-terminated connection, suggesting that OTH may not be indicative of an attack. [KB5]
- *knowledge*: KB6 notes that DNS traffic uses UDP and has no TCP state, implying that OTH may be a benign artifact in background services such as DNS, which are common in normal network operations. [KB6]

## Alternative explanations

- The connection state OTH (observed in OBS1) is not a standard state like S1 or SF, and KB4 and KB5 explain that OTH typically indicates half-open or abnormal TCP connections, such as when a SYN is sent without a SYN-ACK. KB6 notes that DNS traffic uses UDP and has no TCP state, suggesting that OTH may be a benign artifact in background services like DNS or web traffic. This implies that the flow could represent a legitimate service interaction rather than an attack. [OBS1, KB4, KB5, KB6]

## Limitations

- The model predicts 'web' with high confidence, but the connection state OTH is not a standard benign state and may indicate abnormality. However, KB4 and KB5 show that OTH can be a benign half-open connection, especially in background services.
- The duration is long, but benign traffic can also have long durations (e.g., file downloads or DNS queries), and no error indicators (like HTTP status errors) are present (OBS1), which weakens the attack signal.
- The detector's conformal set contains only 'web', but no evidence confirms that this is an actual web attack (e.g., HTTP request/response, payload, or error codes). The SHAP features are consistent with web traffic, but do not confirm malicious intent.

## Recommended response

Given the conflicting interpretations of OTH as a benign or anomalous state and the absence of clear attack indicators (e.g., errors, payloads, or known attack patterns), the evidence is insufficient to confirm an attack. A human review is required to determine whether the flow represents legitimate service interaction or an actual attack.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r1719376: 13 features; off-benign: duration=212.0 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted web, set ['web'], scores {'benign': 0.0001311, 'bruteforce': 0.0001328, 'dos': 0.05465, 'probe': 0.0001365, 'web': 0.945} |
| SHAP3 | explain_prediction | C7 | SHAP for web (raw log-odds): duration +1.724, src_bpp +1.683, dst_pkts +1.413, conn_state +1.152, r_data +0.6232 |
| KB4 | search_knowledge | C9 | zeek-conn-2: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 2) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB6 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 10/10
- claims flagged by the automatic check: 0/7
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

160.681 s, 6 llm calls, 4 tool calls, 9430 input / 1154 output tokens, 3982.13 J package energy (3643.733 J above idle), peak rss 5213.5 MB
