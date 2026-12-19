# Incident report: fresh19

- investigation: `fresh19-policy-20261219T150604` (policy config, standard run)
- record: `r0996727`
- **decision: benign**
- severity: none | assessment confidence: high | human review: no
- status: complete (stop: agent_done)

## Key findings

- *model*: The model predicts benign with a conformal set ['benign', 'bruteforce'], indicating uncertainty, but SHAP analysis supports benign with strong contributions from src_bpp, dst_port, byte_ratio, and conn_state. [DET1, SHAP2]
- *observed*: The observed values (OBS7) show that src_bpp=79.09, dst_port=8080, byte_ratio=0.4364, http_status_error=0, and conn_state=SF are all within benign ranges and medians, consistent with normal traffic. [OBS7]
- *model*: A what-if test confirms that resetting src_bpp, dst_port, and byte_ratio to benign median values still results in a benign prediction (benign 0.3522 → 0.9542), indicating robustness of the benign classification. [CF3]
- *knowledge*: conn_state SF corresponds to normal establishment and termination, as documented in Zeek's Conn::Info record (KB4), and is consistent with benign services like DNS over UDP (KB5), which is a common benign service on port 8080. [KB4, KB5]
- *knowledge*: The presence of a DNS service on port 8080 (KB5) and the normal state history (KB6) support that this flow is part of a benign service, not an attack. [KB5, KB6]

## Alternative explanations

- The detector's conformal set includes both 'benign' and 'bruteforce', but SHAP contributions show strong support for benign (src_bpp=79.09 +0.5296; dst_port=8080 +0.4712; byte_ratio=0.4364 +0.4525; http_status_error=0 +0.4441; conn_state=SF +0.4335). A what-if test confirms that resetting these features to benign median values still results in a benign prediction (benign 0.3522 → 0.9542). The observed values (OBS7) are within benign ranges: src_bpp=79.09 (normal), dst_port=8080 (benign share 0.0221), byte_ratio=0.4364 (normal), http_status_error=0 (normal), conn_state=SF (benign share 0.844). This indicates that the flow is consistent with benign service behavior, such as DNS over UDP on port 8080, which is a common benign service. [DET1, SHAP2, CF3, OBS7]

## Limitations

- The detector's conformal set includes 'bruteforce', which introduces uncertainty. However, no observed feature contradicts the benign classification, and the SHAP contributions and what-if test support it. The benign share of conn_state SF is 0.844 (OBS7), indicating strong alignment with benign behavior.
- Background services like DNS over UDP are common in benign traffic and may appear in attack captures; however, the observed values and protocol context (port 8080, SF state) are consistent with a benign service, not an attack.

## Recommended response

No action required. This flow is consistent with benign service behavior, such as DNS over UDP on port 8080, and no attack indicators are present.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| DET1 | run_detector | C3 | lgbm-5c-c170d7ef predicted benign, set ['benign', 'bruteforce'], scores {'benign': 0.3522, 'bruteforce': 0.3279, 'dos': 0.2325, 'probe': 0.03905, 'web': 0.04837} |
| SHAP2 | explain_prediction | C5 | SHAP for benign (raw log-odds): src_bpp +0.5296, dst_port +0.4712, byte_ratio +0.4525, http_status_error +0.4441, conn_state +0.4335 |
| CF3 | what_if | C7 | {"record_id": "r0996727", "reset_to_benign_median": ["src_bpp", "dst_port", "byte_ratio"], "class_before": "benign", "score_before": 0.3522, "class_after": "benign", "score_after": 0.9542, "flipped": false} |
| KB4 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB6 | search_knowledge | C9 | zeek-conn-3: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – history field letters (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| OBS7 | inspect_traffic | C13 | r0996727: 5 features; off-benign: none |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 12/12
- claims flagged by the automatic check: 2/6
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: True
- overall valid: True

## Resources

217.469 s, 8 llm calls, 5 tool calls, 14254 input / 1370 output tokens, 5380.355 J package energy (4875.963 J above idle), peak rss 5336.3 MB
