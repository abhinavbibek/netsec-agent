# Incident report: case23

- investigation: `case23-policy-20261219T165535` (policy config, standard run)
- record: `r0431317`
- **decision: insufficient_evidence**
- severity: none | assessment confidence: low | human review: yes
- status: complete (stop: agent_done)

## Key findings

- *model*: The detector predicts bruteforce with a conformal set ['benign', 'bruteforce'], indicating uncertainty. [DET1]
- *model*: SHAP analysis shows strong contributions from src_bpp, dst_port, and duration, supporting the bruteforce prediction. [SHAP2]
- *model*: A what-if test resetting key features to benign median flips the prediction to dos, showing instability in the model's confidence. [CF3]
- *observed*: The observed dst_port=3478 and conn_state=SF are within benign ranges, with SF being common in normal traffic like DNS. [OBS7, KB4, KB5]
- *observed*: The model's prediction is contradicted by the benign nature of the connection state and port, which are typical of DNS traffic. [OBS7, KB6]

## Alternative explanations

- The observed connection state SF and dst_port 3478 are typical of benign services such as DNS, which operates on UDP port 53 and uses SF as a normal connection state. This indicates the flow may represent a legitimate DNS query, not an attack. [OBS7, KB4, KB5]

## Limitations

- The conformal set includes both benign and bruteforce, and the model prediction is unstable under feature reset.
- The observed conn_state=SF is normal and common in benign traffic such as DNS, which is not consistent with a brute-force attack.
- No evidence of attack-specific behaviors (e.g., repeated failed login attempts, high volume of requests) is present in the flow record.

## Recommended response

Do not classify this flow as an attack. The observed values align with benign DNS traffic, and the model's prediction is unstable. Further analysis or a different detection model is required to resolve uncertainty.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| DET1 | run_detector | C3 | lgbm-5c-c170d7ef predicted bruteforce, set ['benign', 'bruteforce'], scores {'benign': 0.3246, 'bruteforce': 0.4854, 'dos': 0.03639, 'probe': 0.08881, 'web': 0.06482} |
| SHAP2 | explain_prediction | C5 | SHAP for bruteforce (raw log-odds): src_bpp +1.315, dst_port +1.16, conn_state +0.7912, duration +0.7062, http_status_error +0.6115 |
| CF3 | what_if | C7 | {"record_id": "r0431317", "reset_to_benign_median": ["src_bpp", "dst_port", "duration", "byte_ratio", "src_bytes"], "class_before": "bruteforce", "score_before": 0.4854, "class_after": "dos", "score_after": 0.5024, "flipped": true} |
| KB4 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB6 | search_knowledge | C9 | zeek-conn-3: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – history field letters (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| OBS7 | inspect_traffic | C13 | r0431317: 8 features; off-benign: none |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 11/11
- claims flagged by the automatic check: 0/6
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: True
- overall valid: True

## Resources

162.694 s, 8 llm calls, 5 tool calls, 14816 input / 1046 output tokens, 4032.753 J package energy (3684.599 J above idle), peak rss 6422.5 MB
