# Incident report: case11

- investigation: `case11-lean-20261218T233451` (lean config, diagnostic run)
- record: `r0442313`
- **decision: insufficient_evidence**
- severity: none | assessment confidence: low | human review: yes
- status: incomplete (stop: agent_done)

## Key findings

- *observed*: The flow shows a service=ftp with a benign share of 0.0, indicating it is not typical in benign traffic. [OBS1]
- *model*: The detector predicts bruteforce with a score of 1.0, and the conformal set includes only bruteforce, suggesting a high model confidence in an attack. [DET2]
- *model*: SHAP analysis shows a strong negative contribution from dst_port=21 and service=ftp, which supports the model's prediction of bruteforce. [SHAP3]
- *observed*: The connection state is SF (established), and the history includes stable patterns (ShAdtDTaFf), which are typical of legitimate, benign sessions. [OBS1]
- *model*: The model's prediction of bruteforce is contradicted by the observed connection state and history, which align with benign service behavior. [OBS1, DET2]

## Alternative explanations

- FTP service with established connection state (SF) and a history indicating a stable session (ShAdtDTaFf) is consistent with a legitimate, benign file transfer. The low benign share for service=ftp may reflect rarity in training data, not actual malicious intent. [OBS1: service=ftp (benign share 0.0), OBS1: conn_state=SF (benign share 0.844), OBS1: history=ShAdtDTaFf]

## Limitations

- The search_knowledge tool is unavailable, so no knowledge passage confirms whether FTP service in established connections is typically benign or malicious.
- The benign share for service=ftp is 0.0, which may reflect data bias rather than actual absence of benign use.
- The detector's conformal set includes only bruteforce, yet the observed connection state and history suggest a legitimate session.
- required evidence missing from: search_knowledge

## Recommended response

Human review is required to validate whether FTP service in established connections is typically benign or if the model is misclassifying legitimate traffic as bruteforce.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r0442313: 13 features; off-benign: service=ftp, dst_port=21 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted bruteforce, set ['bruteforce'], scores {'benign': 2.025e-05, 'bruteforce': 1.0, 'dos': 4.471e-06, 'probe': 1.232e-05, 'web': 5.486e-07} |
| SHAP3 | explain_prediction | C7 | SHAP for benign (raw log-odds): dst_port -1.004, byte_ratio +0.5814, http_status_error +0.4318, service -0.3593, dst_bpp +0.3385 |

## Validation

- hash chain intact: True
- required tools completed: False (missing ['search_knowledge'])
- cited evidence ids resolving: 9/9
- claims flagged by the automatic check: 0/6
- failed tool calls kept in trace: 1
- follow-up on ambiguous conformal set: not needed
- overall valid: False

## Resources

139.003 s, 6 llm calls, 4 tool calls, 8873 input / 1062 output tokens, 3447.46 J package energy (2780.318 J above idle), peak rss 4349.2 MB
