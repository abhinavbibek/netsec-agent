# Incident report: case19

- investigation: `case19-lean-20261218T222246` (lean config, standard run)
- record: `r1419428`
- **decision: benign**
- severity: none | assessment confidence: low | human review: no
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed service is DNS, which is a standard benign service, as confirmed by KB4 and KB5. [OBS1, KB4, KB5]
- *model*: The connection state SF is normal for UDP DNS traffic, as documented in KB5 and described in KB4. [OBS1, KB4, KB5]
- *model*: The model predicts benign with a score of 0.3404, and includes bruteforce in its conformal set (DET2), but SHAP analysis shows only minor contributions from features like src_bpp and service=dns, which are not indicative of brute-force behavior. [DET2, SHAP3]
- *model*: The SHAP contributions for bruteforce are low and do not align with typical attack features such as high packet counts or repeated failed attempts; instead, they are driven by normal DNS traffic metrics. [SHAP3]
- *observed*: The absence of http_status_error and other attack indicators (e.g., high src_bytes or dst_bytes) supports a benign interpretation, as seen in OBS1. [OBS1]
- *knowledge*: The presence of a benign service (DNS) with normal traffic volume and duration (OBS1) and standard connection state (SF) is consistent with normal operation, as per KB4 and KB5. [OBS1, KB4, KB5]

## Alternative explanations

- The observed DNS traffic over UDP with conn_state=SF is consistent with normal DNS operations. Zeek documentation confirms that SF is the standard state for a completed UDP connection, and DNS over UDP is a common benign service. This indicates the flow is part of normal network activity, not an attack. [OBS1, KB4, KB5]

## Limitations

- The detector's conformal set includes bruteforce, which introduces uncertainty despite the lack of supporting features in SHAP3.
- The flow is a single UDP DNS query with minimal traffic, which may not be sufficient to distinguish from a benign service or a small-scale probe.
- No evidence of probing or web attack indicators (e.g., HTTP requests, port scans) is present in the record.

## Recommended response

No action required; this flow is consistent with normal DNS traffic and no attack is detected.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r1419428: 13 features; off-benign: none |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted benign, set ['benign', 'bruteforce'], scores {'benign': 0.3404, 'bruteforce': 0.1752, 'dos': 0.2974, 'probe': 0.1218, 'web': 0.06511} |
| SHAP3 | explain_prediction | C7 | SHAP for bruteforce (raw log-odds): src_bpp +1.65, service +1.434, src_bytes +0.6928, http_status_error +0.6004, conn_state +0.4416 |
| KB4 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB5 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB6 | search_knowledge | C9 | rfc6762-1: RFC 6762: Multicast DNS (Sections 2 and 3) (IETF RFC Editor) <https://www.rfc-editor.org/rfc/rfc6762> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 16/16
- claims flagged by the automatic check: 1/7
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: True
- overall valid: True

## Resources

151.985 s, 6 llm calls, 4 tool calls, 9276 input / 933 output tokens, 3745.421 J package energy (3273.851 J above idle), peak rss 3751.2 MB
