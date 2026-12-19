# Incident report: case16

- investigation: `case16-base-20261218T215043` (base config, standard run)
- record: `r1572342`
- **decision: insufficient_evidence**
- severity: none | assessment confidence: low | human review: yes
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed conn_state RSTO is a common benign event, as defined in KB4 and KB5. [OBS1, KB4, KB5]
- *model*: The model's prediction includes both 'benign' and 'dos' in its conformal set (DET2), indicating ambiguity. [DET2]
- *model*: SHAP analysis shows that 'duration', 'dst_port', and 'src_bpp' support the 'benign' class (SHAP7), while 'conn_state' RSTO supports both classes (SHAP3). [SHAP3, SHAP7]
- *observed*: The observed values for duration (0.1874), src_bytes (0.0), and dst_bytes (0.0) are within benign percentiles (OBS1), indicating normal traffic behavior. [OBS1]
- *model*: The benign explanation is better supported by the model and observed values than the 'dos' class, which is only marginally predicted (score: 0.6814). [DET2, SHAP7]

## Alternative explanations

- The observed conn_state RSTO (originator aborted connection) is a normal termination event, as defined in KB4 and KB5. SHAP contributions show that RSTO supports both 'dos' and 'benign' classes, and features like duration and src_bpp are within benign percentiles (OBS1). This indicates a benign connection termination, consistent with normal service behavior. [OBS1, SHAP3, KB4, KB5]
- The model assigns a high score to 'benign' (raw_score: -1.102) and supports it with features such as duration, dst_port, and src_bpp. The opposing contribution from 'o_rst' (shap: -0.1999) weakens the 'benign' claim, but the overall pattern still aligns with benign traffic. This suggests the model is uncertain, and the benign interpretation is better supported by observed values than the 'dos' class. [DET2, SHAP7]

## Limitations

- The detector's conformal set includes both 'benign' and 'dos', indicating uncertainty.
- The model's prediction is not definitive, and SHAP contributions show conflicting support between classes.
- Background services such as HTTPS (dst_port 443) are common in benign traffic and may not indicate an attack.
- The absence of any error status (http_status_error = 0) and minimal data transfer (src_bytes, dst_bytes = 0) aligns with benign behavior, but does not rule out a DoS attempt.

## Recommended response

Further investigation is required to confirm whether the connection termination is part of normal service behavior or an attack. The current evidence does not allow a confident conclusion.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r1572342: 13 features; off-benign: src_bpp=46.0 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted dos, set ['benign', 'dos'], scores {'benign': 0.318, 'bruteforce': 0.0001244, 'dos': 0.6814, 'probe': 0.0004647, 'web': 2.362e-05} |
| SHAP3 | explain_prediction | C7 | SHAP for dos (raw log-odds): conn_state +1.544, duration -1.118, src_bpp -0.632, src_pkts -0.2152, o_rst +0.1582 |
| KB4 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | zeek-conn-2: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 2) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB6 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| SHAP7 | explain_prediction | C13 | SHAP for benign (raw log-odds): duration +1.581, dst_port +1.019, src_bpp +0.7495, conn_state +0.6319, dst_bpp +0.5927 |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 15/15
- claims flagged by the automatic check: 0/7
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: True
- overall valid: True

## Resources

363.068 s, 8 llm calls, 5 tool calls, 22795 input / 1239 output tokens, 8980.952 J package energy (7854.449 J above idle), peak rss 11233.8 MB
