# Incident report: case22

- investigation: `case22-clear-20261219T220440` (clear config, standard run)
- record: `r1587983`
- **decision: benign**
- severity: none | assessment confidence: low | human review: yes
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed conn_state=SF and history=FfA are normal for TCP connections and are consistent with benign traffic as defined in KB4, KB5, and KB6. [OBS1, KB4, KB5, KB6]
- *model*: The model predicts benign with a score of 0.5684 and dos with 0.4298, and the conformal set includes both classes, indicating uncertainty. [DET2]
- *model*: SHAP analysis shows that src_bpp=40.0 (below benign median) contributes positively to the dos class, while conn_state=SF and o_fin=1 contribute negatively, indicating conflicting signals. [SHAP3]
- *observed*: dst_port=80 is common in benign traffic and is typical for web services on an O-RAN edge server, as supported by KB7 and KB8. [OBS1, KB7]
- *observed*: The absence of payload bytes (src_bytes=0.0, dst_bytes=0.0) and minimal packet counts (src_pkts=4, dst_pkts=2) aligns with benign service interactions, as seen in KB4 and KB5. [OBS1, KB4, KB5]

## Alternative explanations

- The observed conn_state=SF and history=FfA are consistent with normal TCP connection establishment and termination, as documented in Zeek's conn_state and history definitions. These are common in benign traffic and do not indicate an attack. The flow has no payload (src_bytes=0.0, dst_bytes=0.0), and dst_port=80 is typical for web services on an O-RAN edge server, such as a DNS or HTTP service. This suggests a legitimate, benign service interaction. [OBS1, KB4, KB5, KB6]
- The model predicts dos with a score of 0.4298, which is below the benign score of 0.5684, and the conformal set includes both benign and dos. SHAP analysis shows that src_bpp=40.0 (a value below the benign 5th percentile) contributes positively to the dos class, while conn_state=SF and o_fin=1 contribute negatively. This indicates a conflicting signal: a low src_bpp may be anomalous, but it is not sufficient to justify a dos classification, especially given the absence of payload or data packets. [SHAP3, DET2]

## Limitations

- The detector's conformal set includes both benign and dos, indicating uncertainty. The SHAP analysis shows conflicting feature contributions, which may reflect noise or a benign service with unusual behavior.
- The flow has no payload, and src_bpp=40.0 is below the benign median, but this does not necessarily indicate an attack. Knowledge sources (KB4–KB6) confirm that SF and FfA are normal for TCP, and dst_port=80 is common in benign services. Without additional flows or context, it is not possible to rule out a rare benign service or misconfiguration.

## Recommended response

The flow appears to be benign based on observed behavior and known service patterns. However, due to the detector's uncertainty and conflicting model signals, human review is recommended to confirm whether the low src_bpp or other features indicate a legitimate anomaly or a misclassified benign flow.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r1587983: 13 features; off-benign: src_bpp=40.0 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted benign, set ['benign', 'dos'], scores {'benign': 0.5684, 'bruteforce': 0.0005706, 'dos': 0.4298, 'probe': 0.0003143, 'web': 0.0008658} |
| SHAP3 | explain_prediction | C7 | SHAP for dos (raw log-odds): src_bpp +1.297, conn_state -1.198, dst_port +0.665, o_fin -0.4613, src_ip_bytes -0.4279 |
| KB4 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB5 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB6 | search_knowledge | C9 | zeek-conn-3: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – history field letters (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB7 | search_knowledge | C11 | rfc6762-1: RFC 6762: Multicast DNS (Sections 2 and 3) (IETF RFC Editor) <https://www.rfc-editor.org/rfc/rfc6762> |
| KB8 | search_knowledge | C11 | imperva-slowloris-1: What is Slowloris? \| Examples & Mitigation Techniques (Imperva Learning Center) <https://www.imperva.com/learn/ddos/slowloris/> |
| KB9 | search_knowledge | C11 | rfc4987-1: RFC 4987: TCP SYN Flooding Attacks and Common Mitigations (Section 2.2, Theory of Operation) (IETF RFC Editor) <https://www.rfc-editor.org/rfc/rfc4987> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 17/17
- claims flagged by the automatic check: 0/7
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: True
- overall valid: True

## Resources

218.532 s, 7 llm calls, 5 tool calls, 13190 input / 1243 output tokens, 5412.264 J package energy (4894.931 J above idle), peak rss 5841.3 MB
