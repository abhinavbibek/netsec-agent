# Incident report: fresh05

- investigation: `fresh05-policy-20261219T133852` (policy config, standard run)
- record: `r1543228`
- **decision: attack**, suspected class **dos**
- severity: medium | assessment confidence: medium | human review: no
- status: complete (stop: agent_done)

## Key findings

- *model*: The detector predicts a 'dos' attack with high confidence, as indicated by DET1: dos score 1.0, probe score 1.004e-06, benign score 8.664e-07, and a conformal set containing only 'dos'. [DET1]
- *observed*: The observed traffic shows a duration of 53.37 seconds, src_bytes=0.0, dst_bytes=0.0, src_pkts=40, dst_pkts=0, and conn_state=S0. This is consistent with a connection attempt that did not result in data exchange, which is a hallmark of a DoS attack. [OBS2]
- *model*: SHAP3 shows strong positive contributions to the 'dos' prediction from conn_state=S0 (+1.32), dst_port=80 (+0.7471), and duration=53.37 (+0.7295), indicating that these features are key drivers of the model's decision. The contribution from src_pkts=40 (+0.693) and src_ip_bytes=1120 (+0.487) further supports the presence of a sustained connection attempt. [SHAP3]
- *knowledge*: KB4 defines conn_state=S0 as a connection attempt with no reply, which is a known pattern in both benign and malicious traffic. However, in the context of a DoS attack, such a state is often used to exhaust server resources without establishing a valid session. [KB4]
- *knowledge*: KB5 provides the full state history notation, where 's' indicates a SYN without ACK, 'h' a SYN-ACK, and 'a' a pure ACK. The absence of data (dst_pkts=0) and the presence of S0 suggest no handshake occurred, which is consistent with a failed connection attempt. [KB5]
- *knowledge*: KB6 clarifies that S0 is distinct from S1 and SF, and that S0 implies no reply was received, which is a common behavior in DoS attacks where the attacker sends SYN packets without expecting a response. [KB6]

## Alternative explanations

- conn_state=S0 is defined as a connection attempt with no reply, which is common in benign traffic such as DNS or MDNS queries. The observed value of S0 in this flow, combined with zero byte and packet counts, may reflect a benign service initialization rather than an attack. [OBS2, KB4]

## Limitations

- The observed flow has zero data transfer (src_bytes=0.0, dst_bytes=0.0), which may be typical of benign service initialization (e.g., DNS or MDNS), and thus the absence of data does not definitively rule out benign activity.
- The model's prediction is based on a single flow with limited features; a single flow may not represent a sustained or damaging attack, and the attack may be isolated or part of a larger pattern not captured here.

## Recommended response

Monitor for additional flows with similar patterns (S0, dst_port=80, long duration) and correlate with other network flows to confirm whether this is part of a broader DoS campaign.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| DET1 | run_detector | C3 | lgbm-5c-c170d7ef predicted dos, set ['dos'], scores {'benign': 8.664e-07, 'bruteforce': 6.943e-08, 'dos': 1.0, 'probe': 1.004e-06, 'web': 2.632e-08} |
| OBS2 | inspect_traffic | C7 | r1543228: 8 features; off-benign: none |
| SHAP3 | explain_prediction | C9 | SHAP for dos (raw log-odds): src_bpp +1.861, conn_state +1.32, dst_port +0.7471, duration +0.7295, src_pkts +0.693 |
| KB4 | search_knowledge | C11 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C11 | zeek-conn-3: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – history field letters (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB6 | search_knowledge | C11 | zeek-conn-2: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 2) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 8/8
- claims flagged by the automatic check: 1/7
- failed tool calls kept in trace: 1
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

180.422 s, 7 llm calls, 5 tool calls, 12033 input / 1221 output tokens, 4462.949 J package energy (3914.656 J above idle), peak rss 6056.1 MB
