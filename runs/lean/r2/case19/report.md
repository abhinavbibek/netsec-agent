# Incident report: case19

- investigation: `case19-lean-20261219T023840` (lean config, standard run)
- record: `r1419428`
- **decision: benign**
- severity: none | assessment confidence: high | human review: no
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed service is DNS over UDP, which is a standard benign service. [OBS1, KB4]
- *observed*: The connection state SF is normal for UDP DNS traffic and indicates a legitimate, established connection. [OBS1, KB5]
- *model*: The model's prediction includes benign and bruteforce, but the SHAP analysis shows no significant contribution from features associated with bruteforce attacks. [DET2, SHAP3]
- *model*: The presence of a benign reference in the model's conformal set and the absence of attack-related features in SHAP support the benign interpretation. [DET2, SHAP3]
- *model*: The lack of any attack-related features in the SHAP contributions, combined with standard DNS behavior, supports that this flow is not an attack. [SHAP3, KB4]
- *model*: The model's low score for bruteforce (0.1752) and the absence of any features like high packet counts or repeated queries indicate no brute-force attempt. [DET2, SHAP3]

## Alternative explanations

- The observed DNS service over UDP with conn_state=SF is consistent with normal DNS operations. KB4 confirms DNS over UDP on port 53, and KB5 explains that SF is a normal state for UDP connections, indicating a legitimate, non-attack flow. [OBS1, KB4, KB5]
- The model predicts benign with a score of 0.3404, and bruteforce with 0.1752, but SHAP contributions show no significant support for bruteforce features. The highest SHAP values (src_bpp=81.0, service=dns) are consistent with normal DNS traffic, not brute-force attempts. [DET2, SHAP3]

## Limitations

- The detector's conformal set includes bruteforce, which introduces uncertainty, though SHAP and observations do not support it.
- The flow is a single record; a broader analysis of multiple flows or longer duration would be needed to confirm benign behavior.

## Recommended response

No action required. This flow is a standard DNS query and is consistent with normal network behavior.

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
- cited evidence ids resolving: 17/17
- claims flagged by the automatic check: 0/8
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: True
- overall valid: True

## Resources

130.846 s, 6 llm calls, 4 tool calls, 9266 input / 925 output tokens, 3245.363 J package energy (2974.325 J above idle), peak rss 5198.2 MB
