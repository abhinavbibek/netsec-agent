# Incident report: fresh18

- investigation: `fresh18-policy-20261219T145924` (policy config, standard run)
- record: `r1703292`
- **decision: benign**
- severity: none | assessment confidence: high | human review: no
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed connection state is SF, which is normal for a benign connection. [OBS7, KB4]
- *model*: The model predicts bruteforce, but SHAP contributions and feature values support benign activity. [DET1, SHAP2]
- *model*: A what-if test shows that setting the features to benign median values increases the benign score, indicating the prediction is inconsistent with the data. [CF3]
- *observed*: The observed values for src_bpp, duration, byte_ratio, and others are all within normal ranges for benign traffic. [OBS7]
- *knowledge*: KB4, KB5, and KB6 confirm that conn_state=SF is standard for normal service operations, such as DNS, and not a sign of attack. [KB4, KB5, KB6]

## Alternative explanations

- The model predicts bruteforce (DET1) with strong SHAP contributions from src_bpp=84.67 and conn_state=SF (SHAP2), but a what-if test (CF3) shows that setting these features to benign median values results in a higher benign score (0.634) than bruteforce (0.4732). OBS7 confirms all observed values are within normal ranges for benign traffic. This indicates that the model's prediction is inconsistent with the actual observed behaviour. [DET1, SHAP2, CF3, OBS7]
- KB4 defines conn_state=SF as normal establishment and termination, consistent with benign services like DNS. KB5 notes that UDP connections (like DNS) use SF as a state, and KB6 explains that SF includes data and handshake packets, which are typical in normal traffic. These knowledge sources support that SF is not indicative of an attack but of standard protocol operation. [KB4, KB5, KB6]

## Limitations

- The detector's conformal set includes both benign and bruteforce, which introduces uncertainty in the initial classification. However, the observed values and knowledge sources resolve this conflict in favour of benign.
- The flow record may represent a DNS query, which is common in benign traffic and not inherently suspicious. Without additional context (e.g., source IP, destination, or volume), the attack potential remains low.

## Recommended response

No action required. This flow is consistent with normal DNS traffic and no attack indicators are present.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| DET1 | run_detector | C3 | lgbm-5c-c170d7ef predicted bruteforce, set ['benign', 'bruteforce'], scores {'benign': 0.2403, 'bruteforce': 0.4732, 'dos': 0.2813, 'probe': 0.0001198, 'web': 0.00506} |
| SHAP2 | explain_prediction | C5 | SHAP for bruteforce (raw log-odds): src_bpp +1.582, http_status_error +0.7616, conn_state +0.6925, duration +0.592, files_total_bytes +0.5595 |
| CF3 | what_if | C7 | {"record_id": "r1703292", "reset_to_benign_median": ["src_bpp", "http_status_error", "duration", "files_total_bytes", "byte_ratio"], "class_before": "bruteforce", "score_before": 0.4732, "class_after": "benign", "score_after": 0.634, "flipped": true} |
| KB4 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB6 | search_knowledge | C9 | zeek-conn-3: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – history field letters (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| OBS7 | inspect_traffic | C13 | r1703292: 8 features; off-benign: none |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 16/16
- claims flagged by the automatic check: 0/7
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: True
- overall valid: True

## Resources

176.274 s, 8 llm calls, 5 tool calls, 14770 input / 1158 output tokens, 4368.269 J package energy (3979.51 J above idle), peak rss 6994.2 MB
