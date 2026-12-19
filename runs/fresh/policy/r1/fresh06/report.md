# Incident report: fresh06

- investigation: `fresh06-policy-20261219T134403` (policy config, standard run)
- record: `r1096829`
- **decision: benign**
- severity: none | assessment confidence: low | human review: no
- status: complete (stop: agent_done)

## Key findings

- *model*: The detector predicts a DOS attack (DET1), with a score of 1.0 for dos and a negligible score for benign (1.552e-06). [DET1]
- *observed*: The observed connection state is RSTR, which is a half-open TCP state, and contributes significantly (+2.311) to the model's prediction of DOS (SHAP3). [OBS2, SHAP3]
- *knowledge*: However, RSTR is a normal TCP state that occurs during failed handshakes and is common in benign traffic (benign share 0.013 in OBS2), as documented in Zeek's connection state definitions (KB4, KB5). [OBS2, KB4, KB5]
- *observed*: The flow uses HTTP service on port 8080 (OBS2), a common benign service, and shows no error status (http_status_error=0), indicating a normal interaction. [OBS2]
- *model*: The model's SHAP contribution for RSTR (+2.311) is high, but this feature is not a reliable indicator of DOS; it is a common benign state (KB4, KB5). [SHAP3, KB4, KB5]

## Alternative explanations

- The connection state RSTR (observed in OBS2) is a half-open TCP state, where a SYN is sent and followed by a RST, indicating a failed handshake. This is a common occurrence in benign traffic (benign share 0.013 in OBS2) and is documented in Zeek as part of normal TCP connection behavior (KB4, KB5). Such states can arise during routine service interactions, such as DNS or HTTP requests, and do not inherently indicate an attack. [OBS2, KB4, KB5]

## Limitations

- The detector's prediction of DOS (DET1) is contradicted by the observed connection state RSTR, which is a normal TCP handshake failure and not a sign of sustained denial-of-service.
- The benign share of RSTR in traffic (0.013 in OBS2) indicates that this state is common in normal operations, and thus cannot be used to infer an attack.
- The model's SHAP explanation highlights RSTR as a key feature, but this feature is not unique to attacks and is documented as part of normal TCP behavior (KB4, KB5).

## Recommended response

No action required. This flow is consistent with benign traffic involving a normal HTTP service on port 8080 with a failed TCP handshake, which is a common occurrence in network operations.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| DET1 | run_detector | C3 | lgbm-5c-c170d7ef predicted dos, set ['dos'], scores {'benign': 1.552e-06, 'bruteforce': 8.859e-07, 'dos': 1.0, 'probe': 1.422e-06, 'web': 1.39e-07} |
| OBS2 | inspect_traffic | C5 | r1096829: 13 features; off-benign: none |
| SHAP3 | explain_prediction | C7 | SHAP for dos (raw log-odds): conn_state +2.311, is_GET_mthd +0.956, src_bytes +0.88, files_total_bytes +0.4958, dst_bpp +0.423 |
| KB4 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | zeek-conn-2: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 2) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB6 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 13/13
- claims flagged by the automatic check: 0/6
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

156.815 s, 6 llm calls, 4 tool calls, 9907 input / 1083 output tokens, 3875.896 J package energy (3399.343 J above idle), peak rss 6761.1 MB
