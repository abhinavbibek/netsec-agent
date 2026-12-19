# Incident report: case23

- investigation: `case23-base-20261218T225207` (base config, standard run)
- record: `r0431317`
- **decision: insufficient_evidence**
- severity: none | assessment confidence: low | human review: yes
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed behavior is consistent with benign UDP traffic. [OBS1, KB4, KB5, KB6]
- *model*: The model predicts bruteforce with a score of 0.4854 but includes benign in its conformal set, indicating ambiguity. [DET2, SHAP3, SHAP7]
- *model*: SHAP contributions show that features like conn_state and dst_port support both benign and bruteforce classes, indicating no clear attack signature. [SHAP3, SHAP7]
- *knowledge*: Zeek documentation confirms that conn_state SF and history Dd represent normal establishment and data exchange in UDP, typical of benign services like DNS. [KB4, KB5, KB6]

## Alternative explanations

- The observed values—conn_state SF, history Dd, UDP on port 3478, and short duration—are consistent with normal UDP connection establishment and data exchange. SHAP contributions show that features like conn_state, dst_port, and duration support both benign and bruteforce classes, indicating no unique attack signature. KB4, KB5, and KB6 confirm that SF and Dd represent benign behavior in UDP, typical of services like DNS. This supports a benign interpretation. [OBS1, SHAP3, SHAP7, KB4, KB5, KB6]
- The model assigns a higher score to bruteforce (0.4854) than to benign (0.3246), and the conformal set includes both classes, indicating uncertainty. SHAP3 shows that features such as src_bpp and dst_port support bruteforce, while SHAP7 shows that conn_state and dst_bpp support benign. This conflicting model behavior suggests that the classifier is not confident in its prediction, and the attack classification lacks independent validation. [DET2, SHAP3, SHAP7]

## Limitations

- The detector's conformal set includes both benign and bruteforce, indicating model uncertainty.
- SHAP contributions support both classes, showing no clear attack-specific feature pattern.
- Background services like DNS (port 3478) are typically benign, and the observed values align with normal behavior.
- No evidence of attack indicators such as high packet rates, repeated failed attempts, or error codes is present.

## Recommended response

Human review is required to resolve the ambiguity between benign and bruteforce due to conflicting model outputs and the absence of attack-specific features.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r0431317: 13 features; off-benign: none |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted bruteforce, set ['benign', 'bruteforce'], scores {'benign': 0.3246, 'bruteforce': 0.4854, 'dos': 0.03639, 'probe': 0.08881, 'web': 0.06482} |
| SHAP3 | explain_prediction | C7 | SHAP for bruteforce (raw log-odds): src_bpp +1.315, dst_port +1.16, conn_state +0.7912, duration +0.7062, http_status_error +0.6115 |
| KB4 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB5 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB6 | search_knowledge | C9 | zeek-conn-3: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – history field letters (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| SHAP7 | explain_prediction | C13 | SHAP for benign (raw log-odds): conn_state +0.8641, dst_port +0.7263, duration +0.5816, dst_bpp +0.4735, http_status_error +0.4449 |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 21/21
- claims flagged by the automatic check: 0/6
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: True
- overall valid: True

## Resources

360.118 s, 8 llm calls, 5 tool calls, 23062 input / 1186 output tokens, 8908.539 J package energy (7791.187 J above idle), peak rss 6756.2 MB
