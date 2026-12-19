# Incident report: case17

- investigation: `case17-lean-20261219T022111` (lean config, standard run)
- record: `r1557999`
- **decision: benign**
- severity: none | assessment confidence: low | human review: no
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed behavior matches a benign service: DNS-like queries on port 5353 with no data transfer and a single packet. [OBS1, KB4, KB5]
- *model*: The model predicts 'dos' with a conformal set including 'benign', indicating uncertainty and a potential for benign activity. [DET2]
- *model*: SHAP analysis shows strong contributions from service=dns and dst_port=5353, which are features associated with benign mDNS activity, not attack patterns. [SHAP3]
- *observed*: The absence of any data transfer, error responses, or sustained activity (duration=0.0) contradicts typical DoS or probing behavior, which usually involve multiple packets or sustained connections. [OBS1]

## Alternative explanations

- The observed connection state S0 and destination port 5353 align with multicast DNS (mDNS) as defined in RFC 6762. mDNS is a benign service used for local network discovery, such as on devices with .local domains. The flow shows no data transfer (src_bytes=0.0, dst_bytes=0.0), a single packet (src_pkts=1), and no error responses, which is typical for a one-way mDNS query. This behavior is consistent with normal operation of a local service, not an attack. [OBS1, KB4, KB5]

## Limitations

- The detector's conformal set includes 'benign' and 'bruteforce', which introduces uncertainty. Without further context (e.g., source IP, frequency, or multiple flows), it is not possible to rule out a rare or misclassified attack.
- The model does not distinguish between mDNS and other DNS-like queries, and the benign interpretation relies on external knowledge (KB4, KB5) rather than direct flow features.

## Recommended response

No action required. This flow is consistent with benign mDNS activity on a local network. Monitor for repeated or volumetric flows from the same source to detect potential anomalies.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r1557999: 13 features; off-benign: duration=0.0 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted dos, set ['benign', 'bruteforce'], scores {'benign': 0.1404, 'bruteforce': 0.3051, 'dos': 0.3412, 'probe': 0.01347, 'web': 0.1998} |
| SHAP3 | explain_prediction | C7 | SHAP for benign (raw log-odds): service +1.884, src_bpp +1.179, dst_port +0.645, src_pkts +0.2176, r_rst +0.205 |
| KB4 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | rfc6762-1: RFC 6762: Multicast DNS (Sections 2 and 3) (IETF RFC Editor) <https://www.rfc-editor.org/rfc/rfc6762> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 9/9
- claims flagged by the automatic check: 0/5
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: True
- overall valid: True

## Resources

118.408 s, 6 llm calls, 4 tool calls, 9010 input / 860 output tokens, 2937.05 J package energy (2687.681 J above idle), peak rss 8949.2 MB
