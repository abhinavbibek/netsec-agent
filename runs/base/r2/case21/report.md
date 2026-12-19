# Incident report: case21

- investigation: `case21-base-20261219T025021` (base config, standard run)
- record: `r0610378`
- **decision: benign**
- severity: none | assessment confidence: medium | human review: no
- status: complete (stop: agent_done)

## Key findings

- *observed*: The flow record shows a DNS query over UDP with normal establishment and termination (conn_state SF), which is a standard benign behavior. [OBS1, KB4, KB5]
- *model*: The model predicts benign with a score of 0.3188, and the conformal set includes both benign and bruteforce, indicating ambiguity. [DET2]
- *model*: SHAP contributions for the benign class support this classification, with positive effects from service dns, dst_port 53, and conn_state SF, while no features oppose it. [SHAP3]
- *model*: The SHAP explanation for bruteforce is inconsistent with attack behavior, as features like src_bpp and src_bytes are typical of normal DNS traffic and not indicative of brute-force attempts. [SHAP7]
- *knowledge*: DNS over UDP on port 53 with minimal traffic (duration 0.002241, src_bytes 52.0) is a standard benign operation, as documented in Zeek and RFC standards. [OBS1, KB4, KB6]

## Alternative explanations

- The model assigns a raw score of -1.597 to the bruteforce class, with SHAP contributions from src_bpp, src_bytes, and service dns supporting this prediction. However, these features—such as a single packet, 52 bytes, and DNS service—are typical of normal DNS queries and not indicative of brute-force attacks. The presence of bruteforce in the conformal set is thus not supported by actual observed values or attack mechanisms. [OBS1, DET2, SHAP7]

## Limitations

- The detector's conformal set includes bruteforce, which introduces uncertainty despite no actual features aligning with brute-force attack patterns.
- The model's prediction for bruteforce is not validated by real-world attack indicators such as repeated requests, high packet rates, or error codes.

## Recommended response

No action required; this flow is consistent with normal DNS service operation and is classified as benign based on observed behavior, model explanation, and domain knowledge.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r0610378: 13 features; off-benign: duration=0.002241 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted benign, set ['benign', 'bruteforce'], scores {'benign': 0.3188, 'bruteforce': 0.2112, 'dos': 0.3054, 'probe': 0.08848, 'web': 0.07609} |
| SHAP3 | explain_prediction | C7 | SHAP for benign (raw log-odds): service +1.521, http_status_error +0.5837, dst_port +0.5728, byte_ratio +0.4154, dst_bpp +0.3915 |
| KB4 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB5 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB6 | search_knowledge | C9 | rfc6762-1: RFC 6762: Multicast DNS (Sections 2 and 3) (IETF RFC Editor) <https://www.rfc-editor.org/rfc/rfc6762> |
| SHAP7 | explain_prediction | C13 | SHAP for bruteforce (raw log-odds): src_bpp +1.815, service +1.478, src_bytes +0.7424, http_status_error +0.601, src_pkts +0.4497 |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 12/12
- claims flagged by the automatic check: 0/6
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: True
- overall valid: True

## Resources

323.203 s, 8 llm calls, 5 tool calls, 22425 input / 1074 output tokens, 7995.814 J package energy (7326.321 J above idle), peak rss 6869.0 MB
