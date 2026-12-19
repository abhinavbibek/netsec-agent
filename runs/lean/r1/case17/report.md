# Incident report: case17

- investigation: `case17-lean-20261218T220509` (lean config, standard run)
- record: `r1557999`
- **decision: benign**
- severity: none | assessment confidence: high | human review: no
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed behaviour of service=dns and dst_port=5353 is consistent with multicast DNS (mDNS), a benign service used for local network discovery. [OBS1, KB4, KB5]
- *model*: The model predicts 'dos' with a conformal set including 'benign', indicating uncertainty and the possibility of a benign flow. [DET2]
- *model*: SHAP analysis shows strong positive contributions to the benign class, with service=dns (+1.884) and src_bpp=166.0 (+1.179), supporting the benign interpretation. [SHAP3]
- *observed*: The connection state S0 (no reply) is typical for a one-way mDNS query and does not indicate an attack or probing activity. [OBS1, KB4]

## Alternative explanations

- The observed service=dns and dst_port=5353 align with multicast DNS (mDNS) as defined in RFC 6762, where DNS-like queries for names ending in '.local.' are sent over UDP port 5353 using multicast. A connection state of S0 (no reply) is typical for such one-way mDNS queries and does not indicate an attack. [OBS1, KB4, KB5]

## Limitations

- The detector's conformal set includes 'benign' and 'bruteforce', which introduces uncertainty. However, SHAP contributions and service/port observations strongly support benign activity.
- Background services like DNS and mDNS are common and may be misclassified by detectors trained on attack flows. This case lacks sustained traffic or error patterns typical of DoS or brute-force attacks.

## Recommended response

No action required; this flow is consistent with benign mDNS activity on a local network.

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
- cited evidence ids resolving: 10/10
- claims flagged by the automatic check: 0/5
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: True
- overall valid: True

## Resources

114.597 s, 6 llm calls, 4 tool calls, 9008 input / 808 output tokens, 2841.608 J package energy (2486.043 J above idle), peak rss 11056.2 MB
