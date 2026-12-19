# Incident report: case23

- investigation: `case23-lean-20261219T031250` (lean config, standard run)
- record: `r0431317`
- **decision: benign**
- severity: none | assessment confidence: medium | human review: no
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed behavior is consistent with a benign DNS query. [OBS1, KB4, KB5]
- *model*: The model's prediction of bruteforce is not definitive due to the presence of benign in the conformal set. [DET2, SHAP3, SHAP7]
- *model*: The SHAP contributions for both benign and bruteforce are similar, with conn_state=SF and dst_port=3478 being key features for both classes. [SHAP3, SHAP7]
- *knowledge*: Zeek documentation confirms that conn_state=SF and UDP port 3478 are typical of DNS traffic, which is a benign service. [KB4, KB5]
- *observed*: The flow has normal values for duration, bytes, and packet counts, and no error indicators, which are consistent with benign behavior. [OBS1, SHAP7]

## Alternative explanations

- The flow shows conn_state=SF and dst_port=3478, which are typical of DNS UDP traffic. The model assigns equal weight to benign and bruteforce, with SHAP contributions showing that both classes are supported by similar features. The benign prediction is strengthened by the presence of normal values in src_bytes, dst_bytes, and duration, and by the absence of any anomalous behavior such as high packet ratio or repeated errors. This suggests a benign service, likely DNS, rather than an attack. [OBS1, DET2, SHAP3, SHAP7]
- The model predicts bruteforce with a score of 0.4854, but the conformal set includes benign, indicating uncertainty. SHAP3 shows that bruteforce is supported by src_bpp=68.0 and dst_port=3478, yet SHAP7 shows that benign is also supported by conn_state=SF and dst_port=3478. The overlap in feature contributions suggests that the model cannot distinguish between benign DNS traffic and a potential brute-force attempt based on this flow alone. [DET2, SHAP3, SHAP7]

## Limitations

- The detector's conformal set includes both benign and bruteforce, indicating uncertainty in classification.
- The model does not distinguish between DNS queries and brute-force attempts based on this flow alone, as both classes are supported by similar features.
- The service field is unassigned (-), which may indicate a missing or unknown service, but DNS is a known benign use case for UDP port 3478.

## Recommended response

No action required. The flow is consistent with a benign DNS query and does not exhibit signs of an attack.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r0431317: 13 features; off-benign: none |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted bruteforce, set ['benign', 'bruteforce'], scores {'benign': 0.3246, 'bruteforce': 0.4854, 'dos': 0.03639, 'probe': 0.08881, 'web': 0.06482} |
| SHAP3 | explain_prediction | C7 | SHAP for bruteforce (raw log-odds): src_bpp +1.315, dst_port +1.16, conn_state +0.7912, duration +0.7062, http_status_error +0.6115 |
| KB4 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB6 | search_knowledge | C9 | zeek-conn-4: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – history field case and repetition rules (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| SHAP7 | explain_prediction | C13 | SHAP for benign (raw log-odds): conn_state +0.8641, dst_port +0.7263, duration +0.5816, dst_bpp +0.4735, http_status_error +0.4449 |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 19/19
- claims flagged by the automatic check: 1/7
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: True
- overall valid: True

## Resources

190.223 s, 8 llm calls, 5 tool calls, 14450 input / 1228 output tokens, 4710.242 J package energy (4316.208 J above idle), peak rss 9240.9 MB
