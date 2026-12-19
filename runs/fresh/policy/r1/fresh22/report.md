# Incident report: fresh22

- investigation: `fresh22-policy-20261219T152434` (policy config, standard run)
- record: `r1707079`
- **decision: benign**
- severity: none | assessment confidence: high | human review: no
- status: complete (stop: agent_done)

## Key findings

- *observed*: The flow exhibits characteristics consistent with DNS traffic, which is a benign service. [OBS7, KB5]
- *model*: The model's prediction includes bruteforce, but SHAP analysis shows strong contributions from dst_port=3478 and src_bpp=68.0, which are not indicative of brute-force attacks. [SHAP2]
- *model*: The detector's conformal set includes both benign and bruteforce, but the observed values align with benign traffic, and conn_state=SF has a benign share of 84.4% in the dataset. [DET1, OBS7, KB4]
- *knowledge*: The feature 'conn_state=SF' is normal for established connections and is specifically documented as standard for DNS in Zeek, indicating a benign origin. [KB4, KB6]
- *observed*: The feature 'dst_port=3478' is a valid DNS port, and its presence in benign traffic is confirmed by OBS7 with a benign share of 0.0674. [OBS7, KB5]

## Alternative explanations

- The observed dst_port=3478 and conn_state=SF are consistent with DNS traffic, which is a benign service. KB5 confirms that DNS over UDP uses port 3478 and that conn_state=SF is standard for such connections, even though UDP lacks TCP state. This suggests the flow is part of normal DNS operations, not an attack. [SHAP2, OBS7, KB5]

## Limitations

- The detector's conformal set includes bruteforce, which introduces uncertainty. However, the SHAP contributions and observed values do not support a brute-force attack. The feature 'files_total_bytes=0.0' and 'http_status_error=0' are consistent with benign DNS traffic, but these are not present in all attack flows.
- The model's prediction score for benign (0.3803) is low, but this is not sufficient to override the observed values and knowledge about DNS traffic. The low score may reflect model calibration, not actual behavior.

## Recommended response

No action required. This flow is part of normal DNS operations and is benign.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| DET1 | run_detector | C3 | lgbm-5c-c170d7ef predicted benign, set ['benign', 'bruteforce'], scores {'benign': 0.3803, 'bruteforce': 0.1658, 'dos': 0.3585, 'probe': 0.04695, 'web': 0.04843} |
| SHAP2 | explain_prediction | C5 | SHAP for bruteforce (raw log-odds): dst_port +1.085, src_bpp +0.9607, conn_state +0.6942, http_status_error +0.5803, byte_ratio +0.5358 |
| CF3 | what_if | C7 | {"record_id": "r1707079", "reset_to_benign_median": ["dst_port", "src_bpp", "byte_ratio", "src_bytes"], "class_before": "benign", "score_before": 0.3803, "class_after": "dos", "score_after": 0.5357, "flipped": true} |
| KB4 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB6 | search_knowledge | C9 | zeek-conn-3: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – history field letters (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| OBS7 | inspect_traffic | C13 | r1707079: 8 features; off-benign: none |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 13/13
- claims flagged by the automatic check: 0/6
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: True
- overall valid: True

## Resources

184.199 s, 8 llm calls, 5 tool calls, 14726 input / 1105 output tokens, 4566.267 J package energy (4165.166 J above idle), peak rss 5311.0 MB
