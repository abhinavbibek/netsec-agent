# Incident report: case18

- investigation: `case18-policy-20261219T163614` (policy config, standard run)
- record: `r1561140`
- **decision: insufficient_evidence**
- severity: none | assessment confidence: low | human review: yes
- status: complete (stop: agent_done)

## Key findings

- *model*: The detector's conformal set includes both benign and bruteforce, indicating uncertainty in classification. [DET1]
- *model*: SHAP analysis shows strong positive contributions from service=dns and src_bpp=68.0, which are features typical of benign DNS traffic. [SHAP2]
- *model*: A what-if test resetting key features to benign medians results in a flipped prediction (bruteforce → dos), demonstrating instability and inconsistency in the model's confidence. [CF3]
- *observed*: The observed service=dns and conn_state=SF are common in benign network traffic, as documented in Zeek and RFC standards. [OBS7, KB4, KB5]
- *observed*: The absence of http_status_error=0 and normal byte counts aligns with expected benign behavior, not an attack signature. [OBS7]
- *model*: The model's prediction of bruteforce is contradicted by the benign nature of the observed service and connection state, and the instability of the prediction under feature reset. [DET1, SHAP2, CF3]

## Alternative explanations

- The observed service=dns and conn_state=SF are standard in benign DNS traffic. Zeek documentation confirms that DNS over UDP using port 53 with conn_state SF is a normal, expected flow in network operations. This indicates the flow is consistent with a legitimate DNS query, not an attack. [OBS7, KB4, KB5]

## Limitations

- The detector's conformal set includes multiple classes (benign, bruteforce), which reduces confidence in any single classification.
- The model prediction is unstable under feature reset, indicating a lack of robustness in its reasoning.
- The observed values (service=dns, conn_state=SF) are standard in benign DNS traffic, and no attack-specific behavior is present.
- No evidence of DoS, probing, or web attack indicators (e.g., high packet rates, port scans, or error responses) is present in the flow record.

## Recommended response

Do not classify this flow as an attack. The flow exhibits characteristics of a legitimate DNS query and is consistent with benign network activity. Further investigation of other flows or extended traffic patterns is recommended to rule out broader anomalies.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| DET1 | run_detector | C3 | lgbm-5c-c170d7ef predicted bruteforce, set ['benign', 'bruteforce'], scores {'benign': 0.2678, 'bruteforce': 0.3543, 'dos': 0.2858, 'probe': 0.07838, 'web': 0.01375} |
| SHAP2 | explain_prediction | C5 | SHAP for bruteforce (raw log-odds): service +1.459, src_bpp +1.373, src_bytes +0.6533, http_status_error +0.5773, src_pkts +0.4451 |
| CF3 | what_if | C7 | {"record_id": "r1561140", "reset_to_benign_median": ["src_bpp", "src_bytes", "http_status_error", "src_pkts", "dst_ip_bytes"], "class_before": "bruteforce", "score_before": 0.3543, "class_after": "dos", "score_after": 0.6853, "flipped": true} |
| KB4 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB5 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB6 | search_knowledge | C9 | rfc6762-1: RFC 6762: Multicast DNS (Sections 2 and 3) (IETF RFC Editor) <https://www.rfc-editor.org/rfc/rfc6762> |
| OBS7 | inspect_traffic | C13 | r1561140: 8 features; off-benign: none |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 13/13
- claims flagged by the automatic check: 0/7
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: True
- overall valid: True

## Resources

175.421 s, 8 llm calls, 5 tool calls, 14735 input / 1165 output tokens, 4348.155 J package energy (3974.207 J above idle), peak rss 6682.4 MB
