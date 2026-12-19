# Incident report: case09

- investigation: `case09-lean-20261218T232959` (lean config, diagnostic run)
- record: `r0499172`
- **decision: attack**, suspected class **probe**
- severity: low | assessment confidence: medium | human review: yes
- status: incomplete (stop: agent_done)

## Key findings

- *observed*: The flow exhibits a rare connection state and port combination inconsistent with benign traffic. [OBS1: conn_state=REJ (benign share 0.00022), OBS1: dst_port=8042 (benign share 0.0)]
- *model*: The model confidently predicts a probe attack with no benign possibility in its conformal set. [DET2: predicted probe; scores probe 1.0, benign 1.377e-07; conformal set ['probe']]
- *model*: SHAP analysis confirms that duration, conn_state, and src_bpp are key drivers of the probe prediction. [SHAP3: duration=9.2e-05 +3.868; conn_state=REJ +3.373; src_bpp=44.0 +1.664]

## Alternative explanations

- A connection with conn_state=REJ and dst_port=8042 is highly anomalous in benign traffic, as both are outside the benign distribution. This suggests the flow may be a legitimate service (e.g., a local debug port) rather than an attack, though such ports are uncommon in benign flows. [OBS1: conn_state=REJ (benign share 0.00022), OBS1: dst_port=8042 (benign share 0.0)]

## Limitations

- The search_knowledge tool was unavailable, so no knowledge passage supports or contradicts the interpretation of conn_state=REJ or dst_port=8042 in a benign context.
- The flow has zero data transfer (src_bytes=0.0, dst_bytes=0.0), which is typical of probes but could also indicate a legitimate ephemeral connection.
- required evidence missing from: search_knowledge

## Recommended response

Block the flow or log it for further inspection, as it matches a probe pattern with strong model and feature-level support.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r0499172: 13 features; off-benign: conn_state=REJ, dst_port=8042, duration=9.2e-05, src_bpp=44.0 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted probe, set ['probe'], scores {'benign': 1.377e-07, 'bruteforce': 6.848e-08, 'dos': 2.287e-06, 'probe': 1.0, 'web': 1.383e-08} |
| SHAP3 | explain_prediction | C7 | SHAP for probe (raw log-odds): duration +3.868, conn_state +3.373, src_bpp +1.664, dst_port +1.034, src_ip_bytes +0.7759 |

## Validation

- hash chain intact: True
- required tools completed: False (missing ['search_knowledge'])
- cited evidence ids resolving: 6/6
- claims flagged by the automatic check: 0/4
- failed tool calls kept in trace: 1
- follow-up on ambiguous conformal set: not needed
- overall valid: False

## Resources

126.136 s, 6 llm calls, 4 tool calls, 8932 input / 922 output tokens, 3131.811 J package energy (2526.423 J above idle), peak rss 3807.3 MB
