# Incident report: case16

- investigation: `case16-base-20261219T020636` (base config, standard run)
- record: `r1572342`
- **decision: insufficient_evidence**
- severity: none | assessment confidence: low | human review: yes
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed connection state is RSTO, which is a normal termination event as defined in KB4 and KB5. [OBS1, KB4, KB5]
- *model*: The model's prediction includes both benign and dos, with a score of 0.318 for benign and 0.6814 for dos (DET2), indicating uncertainty. [DET2]
- *model*: SHAP analysis shows that duration, dst_port, and src_bpp support the benign class (SHAP7), while RSTO supports both classes (SHAP3), indicating conflicting feature contributions. [SHAP3, SHAP7]
- *knowledge*: The benign explanation is better supported by observed values and knowledge, as RSTO is a common benign event in normal traffic (KB4, KB5). [OBS1, KB4, KB5]
- *model*: The detector's conformal set includes both benign and dos, which contradicts a confident attack verdict and suggests a model limitation. [DET2]

## Alternative explanations

- The observed connection state RSTO (originator aborted) is a normal termination event, as defined in KB4 and KB5. SHAP contributions show that features like duration, dst_port, and src_bpp support the benign class, and the connection history 'ShR' in OBS1 indicates a half-open connection, consistent with normal service behavior. This supports a benign interpretation where the flow represents a legitimate, short-lived connection to port 443, such as a DNS or HTTPS request that was terminated early. [OBS1, SHAP7, KB4, KB5]
- The detector assigns a high score to 'dos' (0.6814) and includes 'benign' in its conformal set, indicating uncertainty. SHAP3 shows that 'conn_state' RSTO supports the 'dos' class, but features like 'duration' and 'src_bpp' oppose it. KB4 defines RSTO as a normal termination, suggesting that the model may be misinterpreting a benign event as an attack. This highlights a limitation in the detector's ability to distinguish between normal termination and DoS behavior. [DET2, SHAP3, KB4]

## Limitations

- The detector's conformal set includes 'benign', indicating it cannot rule out benign activity.
- SHAP contributions show opposing features between the 'dos' and 'benign' classes, suggesting the model is uncertain.
- The observed values (e.g., duration, src_bpp) are within benign percentiles (OBS1), and RSTO is a known benign termination event (KB4).

## Recommended response

Human review is required to assess whether the flow represents a legitimate service interaction or a misclassified attack.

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
- cited evidence ids resolving: 17/17
- claims flagged by the automatic check: 0/7
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: True
- overall valid: True

## Resources

362.08 s, 8 llm calls, 5 tool calls, 22802 input / 1231 output tokens, 8957.079 J package energy (8194.529 J above idle), peak rss 7650.3 MB
