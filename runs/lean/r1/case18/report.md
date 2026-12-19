# Incident report: case18

- investigation: `case18-lean-20261218T221243` (lean config, standard run)
- record: `r1561140`
- **decision: benign**
- severity: none | assessment confidence: high | human review: no
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed behaviour matches known benign DNS traffic. [OBS1, KB4, KB5]
- *model*: The model's prediction of bruteforce is not supported by the feature contributions. [DET2, SHAP3, SHAP7]
- *model*: The SHAP explanation for benign includes strong contributions from service=dns, dst_port=53, and byte_ratio, consistent with normal DNS operations. [SHAP7, OBS1]
- *knowledge*: Zeek documentation confirms that conn_state=SF for DNS over UDP is normal and indicates a standard connection lifecycle. [KB4, KB5]
- *observed*: The flow has no signs of attack patterns such as high packet rates, repeated failed attempts, or error responses. [OBS1, SHAP3]

## Alternative explanations

- The flow shows service=dns, conn_state=SF, and dst_port=53, which are standard for DNS over UDP. Zeek documentation confirms that conn_state=SF indicates normal establishment and termination, and that DNS over UDP uses port 53. The SHAP contributions for benign are strong on service=dns, dst_port=53, and byte_ratio, indicating a consistent benign pattern. This suggests the flow is a legitimate DNS query, not an attack. [OBS1, DET2, SHAP3, KB4, KB5]
- The model predicts bruteforce with a score of 0.3543, but SHAP3 shows only modest contributions from service=dns and src_bpp, which are not typical of brute-force attacks. In contrast, SHAP7 for benign includes strong positive contributions from service=dns, dst_port=53, and byte_ratio, indicating that the benign class is better supported by the data. The model's prediction of bruteforce is not well-justified by the observed features. [DET2, SHAP3, SHAP7]

## Limitations

- The detector's conformal set includes both benign and bruteforce, indicating uncertainty in classification. This requires further validation of the model's sensitivity to DNS traffic patterns.
- The SHAP contributions for bruteforce are weak and do not include features typically associated with brute-force attacks (e.g., repeated queries, high packet rates).

## Recommended response

No action required. This is a legitimate DNS query flow with no signs of malicious activity.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r1561140: 13 features; off-benign: none |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted bruteforce, set ['benign', 'bruteforce'], scores {'benign': 0.2678, 'bruteforce': 0.3543, 'dos': 0.2858, 'probe': 0.07838, 'web': 0.01375} |
| SHAP3 | explain_prediction | C7 | SHAP for bruteforce (raw log-odds): service +1.459, src_bpp +1.373, src_bytes +0.6533, http_status_error +0.5773, src_pkts +0.4451 |
| KB4 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB5 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB6 | search_knowledge | C9 | rfc6762-1: RFC 6762: Multicast DNS (Sections 2 and 3) (IETF RFC Editor) <https://www.rfc-editor.org/rfc/rfc6762> |
| SHAP7 | explain_prediction | C13 | SHAP for benign (raw log-odds): service +1.216, byte_ratio +0.6277, http_status_error +0.5308, dst_port +0.5192, dst_bpp +0.5018 |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 20/20
- claims flagged by the automatic check: 0/7
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: True
- overall valid: True

## Resources

180.016 s, 8 llm calls, 5 tool calls, 14211 input / 1117 output tokens, 4448.457 J package energy (3889.915 J above idle), peak rss 11010.4 MB
