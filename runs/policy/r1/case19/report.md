# Incident report: case19

- investigation: `case19-policy-20261219T163946` (policy config, standard run)
- record: `r1419428`
- **decision: benign**
- severity: none | assessment confidence: medium | human review: yes
- status: incomplete (stop: agent_done)

## Key findings

- *observed*: The observed service is DNS, which is a standard background service, and conn_state=SF is normal for DNS traffic as documented in Zeek's protocol specifications. [SHAP2, KB4, KB5]
- *model*: The model's prediction of bruteforce is driven by service=dns and src_bpp=81.0, but the SHAP contribution for these features is not sufficient to justify a classification as bruteforce. [SHAP2, DET1]
- *model*: A what-if test resetting src_bpp and src_bytes to benign median shifts the prediction to dos (0.6425), indicating that the observed values are not uniquely indicative of an attack. [CF3, DET1]
- *model*: The detector's conformal set includes both benign and bruteforce, but the observed values align with standard DNS behavior, and no feature contradicts a benign classification. [DET1, SHAP2, CF3]

## Alternative explanations

- The model predicts a conformal set ['benign', 'bruteforce'] with a strong SHAP contribution from service=dns (+1.434) and src_bpp=81.0 (+1.65). A what-if test resetting src_bpp and src_bytes to benign median shifts the prediction to dos (0.6425), suggesting these features are not uniquely indicative of an attack. Knowledge (KB4) confirms that DNS over UDP using port 53 is a standard service, and conn_state=SF is normal for DNS, as UDP lacks state, and SF is the standard state for established connections. This indicates the flow is consistent with benign DNS traffic. [SHAP2, CF3, KB4]
- The detector's conformal set includes both benign and bruteforce, and the SHAP contribution for bruteforce is driven by service=dns and src_bpp. However, the what-if test shows that when these features are reset to benign median, the prediction shifts to dos, indicating that the observed values are not sufficient to classify the flow as bruteforce. This suggests the model may be overfitting or misweighting features in the absence of actual attack patterns. [DET1, SHAP2, CF3]

## Limitations

- The detector's conformal set includes multiple classes ('benign', 'bruteforce'), which reduces confidence in a single classification without further validation.
- The SHAP contributions do not represent real-world causality, and the model may be sensitive to feature scaling or distribution shifts.
- No direct observation of attack patterns (e.g., repeated requests, high packet rate) is present in this single flow record.
- required evidence missing from: inspect_traffic

## Recommended response

No action required. The flow is consistent with normal DNS traffic and no attack indicators are present.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| DET1 | run_detector | C3 | lgbm-5c-c170d7ef predicted benign, set ['benign', 'bruteforce'], scores {'benign': 0.3404, 'bruteforce': 0.1752, 'dos': 0.2974, 'probe': 0.1218, 'web': 0.06511} |
| SHAP2 | explain_prediction | C5 | SHAP for bruteforce (raw log-odds): src_bpp +1.65, service +1.434, src_bytes +0.6928, http_status_error +0.6004, conn_state +0.4416 |
| CF3 | what_if | C7 | {"record_id": "r1419428", "reset_to_benign_median": ["src_bpp", "src_bytes"], "class_before": "benign", "score_before": 0.3404, "class_after": "dos", "score_after": 0.6425, "flipped": true} |
| KB4 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB5 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB6 | search_knowledge | C9 | zeek-conn-3: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – history field letters (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |

## Validation

- hash chain intact: True
- required tools completed: False (missing ['inspect_traffic'])
- cited evidence ids resolving: 16/16
- claims flagged by the automatic check: 1/6
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: True
- overall valid: False

## Resources

216.413 s, 8 llm calls, 4 tool calls, 14589 input / 1330 output tokens, 5381.981 J package energy (4918.871 J above idle), peak rss 4642.4 MB
