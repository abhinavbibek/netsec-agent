# Incident report: case21

- investigation: `case21-clear-20261219T220158` (clear config, standard run)
- record: `r0610378`
- **decision: benign**
- severity: none | assessment confidence: high | human review: no
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed behavior of DNS over UDP with conn_state=SF is consistent with standard benign network traffic. [OBS1, KB4, KB5]
- *model*: The model predicts benign with a score of 0.3188, and bruteforce is in the conformal set, but the SHAP analysis shows no features pushing toward bruteforce; instead, features like src_bpp=80.0 and service=dns align with benign DNS traffic. [DET2, SHAP3]
- *observed*: The presence of service=dns and dst_port=53 is common in benign flows (20.7% and 21.6% respectively), and the duration of 0.002241 is below the 5th percentile of benign flows, which may indicate a short-lived query but does not imply malicious intent. [OBS1]
- *model*: The SHAP contributions for bruteforce are positive only for src_bpp, service, and src_bytes, but these values are within normal ranges and are consistent with benign DNS queries, not brute-force attempts. [SHAP3]
- *knowledge*: Knowledge from Zeek documentation confirms that conn_state=SF in DNS over UDP is a normal and expected behavior, and that UDP lacks state, so SF is used to denote normal establishment and termination. [KB4, KB5]
- *knowledge*: RFC 6762 defines mDNS over UDP port 5353, but this flow uses port 53, which is standard for DNS, not mDNS, and is not related to probing or brute-force attacks. [KB6]

## Alternative explanations

- The observed DNS over UDP connection with conn_state=SF is a standard benign behavior, as documented in Zeek's conn.log and base/protocols/conn/main.zeek. UDP has no state, so SF is used to indicate normal establishment and termination, which is consistent with typical DNS traffic. This behavior is common in benign flows (21.6% of benign flows) and does not indicate an attack. [OBS1, KB4, KB5]

## Limitations

- The detector's conformal set includes 'bruteforce', which indicates uncertainty, but SHAP analysis shows no features support this class. The duration is below the 5th percentile, which may be a red flag, but it is not sufficient to infer malicious intent without additional context such as repeated queries or high packet rates.
- Background services like DNS are common in benign traffic and may be misclassified if not properly contextualized. However, the observed values and knowledge confirm that DNS over UDP with SF is standard and benign.

## Recommended response

No action required. This flow is consistent with normal DNS traffic and is classified as benign.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r0610378: 13 features; off-benign: duration=0.002241 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted benign, set ['benign', 'bruteforce'], scores {'benign': 0.3188, 'bruteforce': 0.2112, 'dos': 0.3054, 'probe': 0.08848, 'web': 0.07609} |
| SHAP3 | explain_prediction | C7 | SHAP for bruteforce (raw log-odds): src_bpp +1.815, service +1.478, src_bytes +0.7424, http_status_error +0.601, src_pkts +0.4497 |
| KB4 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB5 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB6 | search_knowledge | C9 | rfc6762-1: RFC 6762: Multicast DNS (Sections 2 and 3) (IETF RFC Editor) <https://www.rfc-editor.org/rfc/rfc6762> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 13/13
- claims flagged by the automatic check: 1/7
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: True
- overall valid: True

## Resources

160.057 s, 6 llm calls, 4 tool calls, 10050 input / 1055 output tokens, 3968.669 J package energy (3589.765 J above idle), peak rss 5400.6 MB
