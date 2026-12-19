# Incident report: case05

- investigation: `case05-base-20261218T202624` (base config, standard run)
- record: `r0055134`
- **decision: attack**, suspected class **dos**
- severity: medium | assessment confidence: medium | human review: no
- status: complete (stop: agent_done)

## Key findings

- *observed*: The flow exhibits a connection state of RSTO, which is defined in Zeek documentation as 'connection established, originator aborted (sent a RST)', and is a known indicator in attack traffic. [OBS1, KB4]
- *model*: The model predicts 'dos' with a score of 0.991 and a conformal set of ['dos'], indicating high confidence in this classification with 98% coverage, and no other classes are considered. [DET2]
- *model*: The SHAP analysis shows that 'conn_state' RSTO contributes positively (1.728) to the 'dos' prediction, while 'src_bpp' (46.0) and 'src_pkts' (4) contribute negatively (-0.5233 and -0.1966), indicating that the model sees this as a weak attack pattern with conflicting features. [SHAP3]
- *observed*: The flow has minimal data (src_bytes=0.0, dst_bytes=0.0, duration=0.5481), which is below the benign median (16.52 seconds) and within benign percentiles, suggesting a short-lived, possibly benign interaction. [OBS1]
- *observed*: The history field 'ShR' contains a SYN, ACK, and RST, which is consistent with a normal TCP handshake followed by a reset, a behavior that can occur in benign applications such as closing a browser tab or a short-lived service interaction. [OBS1, KB5]
- *observed*: The absence of data transfer (src_bytes=0, dst_bytes=0) and the low packet counts (src_pkts=4, dst_pkts=2) are typical of benign interactions, such as a client-initiated connection that quickly terminates. [OBS1]
- *model*: The model's prediction of 'dos' is supported by the presence of RSTO and pkt_ratio=0.5, which are both positively weighted in the SHAP contributions, but contradicted by low src_bpp and src_pkts, which are within benign ranges. [SHAP3]

## Alternative explanations

- The observed conn_state value 'RSTO' (originator aborted connection) and history field 'ShR' indicate a connection that was established and then terminated by the originator. This is a common benign behavior in normal TCP sessions, especially when a client closes a connection after a brief exchange. The Zeek documentation (KB4) confirms that RSTO is a valid state, and the history field 'ShR' (SYN, ACK, RST) reflects a handshake followed by a reset, which can occur in normal application behavior, such as closing a browser tab or a short-lived service interaction. This suggests the flow may be benign, not an attack. [OBS1, KB4, KB5]

## Limitations

- The flow has minimal data (zero bytes transferred) and a very short duration (0.5481 seconds), which is typical of benign interactions and may not represent a sustained attack.
- The SHAP contributions show conflicting features: while RSTO supports the 'dos' class, low src_bpp and src_pkts oppose it, suggesting the model may be overfitting to a specific pattern or misinterpreting benign behavior.
- The detector's conformal set is only ['dos'], but the benign share for all features is high (e.g., 0.76 for proto, 0.171 for service), indicating that the flow is statistically typical of benign traffic.
- The attack classification is based on a single flow record, and no additional context (e.g., source IP, destination, frequency, or volume) is available to confirm sustained or malicious behavior.

## Recommended response

Monitor for similar flows with RSTO and low data transfer; if multiple such flows occur in a short time, escalate to investigate for potential DoS activity. However, this single flow should not be treated as a confirmed attack without further context.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r0055134: 13 features; off-benign: src_bpp=46.0 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted dos, set ['dos'], scores {'benign': 0.008324, 'bruteforce': 0.0006451, 'dos': 0.991, 'probe': 1.82e-05, 'web': 4.762e-06} |
| SHAP3 | explain_prediction | C7 | SHAP for dos (raw log-odds): conn_state +1.728, src_bpp -0.5233, pkt_ratio +0.3536, dst_port +0.2196, src_pkts -0.1966 |
| KB4 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | zeek-conn-3: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – history field letters (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB6 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 12/12
- claims flagged by the automatic check: 1/8
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

341.619 s, 6 llm calls, 4 tool calls, 14625 input / 1375 output tokens, 8440.116 J package energy (7380.164 J above idle), peak rss 9540.0 MB
