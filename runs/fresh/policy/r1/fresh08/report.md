# Incident report: fresh08

- investigation: `fresh08-policy-20261219T135611` (policy config, standard run)
- record: `r0516641`
- **decision: attack**, suspected class **probe**
- severity: medium | assessment confidence: medium | human review: no
- status: complete (stop: agent_done)

## Key findings

- *model*: The detector predicts a probe attack with high confidence. [DET1]
- *model*: The model attributes strong positive contributions to the probe class from short duration (2e-06), low src_bpp (44.0), and low src_ip_bytes (88), which are consistent with probing behavior. [SHAP2]
- *observed*: The observed duration (2e-06) is below the benign p05 (median 16.52, percentile 0.0), and src_bpp (44.0) is below the benign p05 (median 150.0, percentile 2.0), indicating atypical behavior consistent with probing. [OBS6]
- *observed*: The destination port 904 is within the benign share, which does not contradict the probe classification, as such ports can be used in reconnaissance. [OBS6]
- *knowledge*: The Zeek connection state 'SF' indicates a normal TCP handshake and termination, which is consistent with a legitimate connection, not a probing attack. [KB3, KB5]
- *knowledge*: DNS over UDP on port 53 is a benign service, and the protocol-level state history (e.g., 's', 'h', 'a', 'f') indicates a standard connection lifecycle, suggesting the flow may represent a legitimate DNS query. [KB4, KB5]

## Alternative explanations

- The connection state is recorded as 'SF' (established and terminated), which is consistent with a normal TCP handshake. DNS over UDP on port 53 is a benign service, and the protocol-level state history (e.g., 's', 'h', 'a', 'f') indicates a standard connection lifecycle. This suggests the flow may represent a legitimate DNS query rather than a probing attack. [KB4, KB5]

## Limitations

- The connection state 'SF' and protocol-level history suggest a legitimate DNS query, which contradicts the probe classification in terms of protocol-level behavior. The observed values (duration, src_bpp) are atypical, but the benign reference for these features is not clearly defined in the context of DNS traffic.
- The detector's conformal set is single-class ('probe'), yet the observed connection state and protocol-level history align with benign DNS traffic, creating a conflict between model prediction and protocol-level semantics.

## Recommended response

Monitor for additional flows from this source or destination that exhibit similar patterns. Investigate whether the port 904 is being used for DNS or other services. Consider whether the flow is part of a legitimate service or a reconnaissance attempt.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| DET1 | run_detector | C3 | lgbm-5c-c170d7ef predicted probe, set ['probe'], scores {'benign': 1.796e-05, 'bruteforce': 2.381e-06, 'dos': 4.266e-05, 'probe': 0.9999, 'web': 4.85e-07} |
| SHAP2 | explain_prediction | C5 | SHAP for probe (raw log-odds): duration +5.091, src_bpp +1.884, src_ip_bytes +1.575, dst_port +1.186, src_pkts +0.5866 |
| KB3 | search_knowledge | C7 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB4 | search_knowledge | C7 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB5 | search_knowledge | C7 | zeek-conn-3: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – history field letters (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| OBS6 | inspect_traffic | C9 | r0516641: 8 features; off-benign: duration=2e-06, src_bpp=44.0, dst_port=904 |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 10/10
- claims flagged by the automatic check: 0/7
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

153.746 s, 6 llm calls, 4 tool calls, 10203 input / 1047 output tokens, 3811.698 J package energy (3448.607 J above idle), peak rss 6102.0 MB
