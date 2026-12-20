# Incident report: case07

- investigation: `case07-lean-20261218T204751` (lean config, standard run)
- record: `r1277734`
- **decision: insufficient_evidence**
- severity: none | assessment confidence: low | human review: yes
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed connection state S1 and destination port 443 are consistent with normal HTTPS traffic, as documented in Zeek (KB4). [OBS1, KB4]
- *model*: The model predicts 'dos' with a score of 0.9511, but SHAP3 shows positive contributions from src_bpp=52.0 and conn_state=S1, which are features typical of benign flows. [DET2, SHAP3]
- *observed*: The absence of data transfer (src_bytes=0, dst_bytes=0) and short duration (16.27s) supports a benign service such as HTTPS, not a DoS attack. [OBS1, KB5]
- *knowledge*: The model's prediction of 'dos' is inconsistent with the actual flow behavior, as described in KB6, which details that Slowloris attacks use incomplete HTTP requests and sustained connections, not short, zero-data flows. [DET2, KB6]

## Alternative explanations

- The connection state S1 (established, not terminated) and destination port 443 are consistent with normal HTTPS traffic. Zeek documentation (KB4) confirms that S1 indicates a valid established connection with no byte counts, which is typical in benign flows. KB5 notes that DNS over UDP uses port 53 and has no state concept, but this does not apply here as port 443 is used. The absence of data transfer (src_bytes=0, dst_bytes=0) and short duration (16.27s) further supports a benign service such as HTTPS, not a DoS attack. [OBS1, KB4, KB5]
- The model predicts 'dos' with a score of 0.9511, but SHAP3 shows positive contributions from src_bpp=52.0 and conn_state=S1, which are features typical of benign flows. KB6 describes Slowloris as an attack that establishes multiple connections with incomplete HTTP headers, which would show different patterns—such as high packet ratio, non-zero data transfer, and sustained connection state. This case lacks such indicators, and the model's prediction may be a false positive due to misalignment with actual benign behavior. [DET2, SHAP3, KB6]

## Limitations

- The detector's prediction of 'dos' is not supported by the observed features, which align with benign HTTPS traffic.
- The SHAP contributions show that features associated with benign flows (e.g., src_bpp, conn_state=S1) are positively weighted, contradicting the model's classification.
- The flow has no data transfer (src_bytes=0, dst_bytes=0), which is atypical for a DoS attack and more typical of a benign service such as HTTPS or DNS.
- The model may be overfit or misaligned with the actual behavior of normal HTTPS connections, especially given the absence of data and short duration.

## Recommended response

Human review is required to validate whether the model's prediction of 'dos' is a false positive or if there is an underlying attack pattern not captured in this flow. The observed values are consistent with a benign HTTPS connection, and the model's prediction does not align with the actual flow behavior or known attack patterns.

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
- cited evidence ids resolving: 14/14
- claims flagged by the automatic check: 0/6
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

162.117 s, 6 llm calls, 4 tool calls, 9149 input / 1183 output tokens, 4014.978 J package energy (3511.973 J above idle), peak rss 5182.3 MB
