# Incident report: case05

- investigation: `case05-policy-20261219T155241` (policy config, standard run)
- record: `r0055134`
- **decision: attack**, suspected class **dos**
- severity: low | assessment confidence: medium | human review: no
- status: complete (stop: agent_done)

## Key findings

- *model*: The detector predicts a dos attack with high confidence (score 0.991) and a single-class conformal set ['dos'], indicating a strong model signal for a DoS attack. [DET1]
- *observed*: The observed connection state is RSTO, which is a normal termination state in Zeek and is common in benign traffic, as documented in KB4 and KB5. [OBS2, KB4, KB5]
- *model*: The SHAP explanation shows a strong positive contribution from RSTO (+1.728), which is consistent with a benign connection termination, and a small negative contribution from src_pkts=4 (-0.1966), which is not indicative of an attack. [SHAP3]
- *knowledge*: The attack mechanism described in KB6 (Slowloris) involves establishing multiple connections with incomplete HTTP requests, which would typically show a higher number of packets or sustained connection attempts. This flow has only 4 source packets and terminates early, which does not match the expected behavior of a Slowloris attack. [KB6]

## Alternative explanations

- The connection state RSTO is a normal termination state in Zeek, documented in KB4 and KB5 as part of standard connection behavior. In benign traffic, RSTO occurs during normal connection termination and is not indicative of an attack. The observed flow has no data transfer (src_bytes=0.0, dst_bytes=0.0), which is consistent with a short-lived connection, and the service is unknown (service=-), which is common in benign or background traffic. This suggests the flow may represent a normal connection attempt that was terminated early, rather than an attack. [OBS2, KB4, KB5]

## Limitations

- The flow has no data transfer (src_bytes=0.0, dst_bytes=0.0), which is atypical for a full DoS attack and suggests a short-lived connection. This may indicate a benign connection attempt rather than a sustained attack.
- The model's prediction of 'dos' is based on a single flow with limited features, and the SHAP contributions show no strong signal from features typically associated with DoS (e.g., high packet rate, sustained duration). The observed duration (0.5481) is normal, and the flow is not sustained.
- The service field is unknown (service=-), which limits the ability to determine if this is a legitimate service request or a probe.

## Recommended response

Monitor for additional flows with similar characteristics. If multiple flows with RSTO and no data transfer are observed, consider a benign explanation. If sustained high packet rates or data transfer are observed, re-evaluate with a broader context.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| DET1 | run_detector | C3 | lgbm-5c-c170d7ef predicted dos, set ['dos'], scores {'benign': 0.008324, 'bruteforce': 0.0006451, 'dos': 0.991, 'probe': 1.82e-05, 'web': 4.762e-06} |
| OBS2 | inspect_traffic | C7 | r0055134: 8 features; off-benign: none |
| SHAP3 | explain_prediction | C9 | SHAP for dos (raw log-odds): conn_state +1.728, src_bpp -0.5233, pkt_ratio +0.3536, dst_port +0.2196, src_pkts -0.1966 |
| KB4 | search_knowledge | C11 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C11 | zeek-conn-3: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – history field letters (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB6 | search_knowledge | C11 | imperva-slowloris-1: What is Slowloris? \| Examples & Mitigation Techniques (Imperva Learning Center) <https://www.imperva.com/learn/ddos/slowloris/> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 9/9
- claims flagged by the automatic check: 1/5
- failed tool calls kept in trace: 1
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

163.696 s, 7 llm calls, 5 tool calls, 12025 input / 1112 output tokens, 4058.263 J package energy (3708.368 J above idle), peak rss 6190.8 MB
