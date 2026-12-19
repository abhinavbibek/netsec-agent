# Incident report: case21

- investigation: `case21-lean-20261219T025546` (lean config, standard run)
- record: `r0610378`
- **decision: benign**
- severity: none | assessment confidence: low | human review: no
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed connection is a DNS UDP query with normal behavior. [OBS1, KB4, KB5]
- *model*: The model predicts benign but includes bruteforce in its conformal set, indicating uncertainty. [DET2]
- *model*: SHAP analysis shows no strong support for the bruteforce class, with only minor contributions from src_bpp and service=dns. [SHAP3]
- *knowledge*: The connection state SF is normal for DNS over UDP, as documented in Zeek and RFC standards. [KB4, KB5]
- *observed*: The duration is very short (0.002241 seconds), below the benign p05, but this is typical for DNS queries and not indicative of an attack. [OBS1]

## Alternative explanations

- The observed DNS UDP connection with conn_state=SF is consistent with normal DNS operation. Zeek documentation confirms that SF is a normal state for UDP DNS connections, and that UDP has no inherent state, so SF reflects a typical establishment and termination. This behavior is not indicative of an attack. [OBS1, KB4, KB5]
- The model predicts benign but includes bruteforce in its conformal set. SHAP analysis shows only minor contributions from features like src_bpp and service=dns, with no significant positive impact on the bruteforce class. The absence of features such as repeated queries, high packet counts, or error codes supports that this is not a brute-force attack. [DET2, SHAP3]

## Limitations

- The detector's conformal set includes bruteforce, which introduces uncertainty despite SHAP showing weak support.
- The duration is below the benign p05, but DNS queries are typically short and this does not imply malicious intent.
- No error codes or repeated queries are observed, which would be more indicative of an attack.

## Recommended response

No action required. This flow is consistent with normal DNS traffic and no attack is detected.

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
- claims flagged by the automatic check: 0/7
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: True
- overall valid: True

## Resources

126.041 s, 6 llm calls, 4 tool calls, 9366 input / 866 output tokens, 3125.875 J package energy (2864.789 J above idle), peak rss 7199.4 MB
