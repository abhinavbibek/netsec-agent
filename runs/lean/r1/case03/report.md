# Incident report: case03

- investigation: `case03-lean-20261218T201651` (lean config, standard run)
- record: `r1563486`
- **decision: benign**
- severity: none | assessment confidence: high | human review: no
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed service is DNS over UDP, which is a standard, benign service. [OBS1, KB4]
- *observed*: The connection state SF indicates a normal establishment and termination, consistent with benign traffic. [OBS1, KB5]
- *model*: The model confidently predicts benign with a score of 0.9934, and the conformal set contains only benign, indicating no attack is likely. [DET2]
- *model*: The SHAP explanation shows that service=dns and dst_port=53 are strong contributors to the benign prediction, supporting the benign interpretation. [SHAP3]
- *knowledge*: Background services like DNS are common and expected in network traffic, and their presence does not imply an attack. [KB4]

## Alternative explanations

- The observed DNS UDP connection with conn_state=SF and dst_port=53 is consistent with normal DNS traffic. Zeek's documentation confirms that SF is a normal establishment and termination state for UDP connections, and DNS over UDP is a standard, benign service. This indicates the flow is part of routine network operations, not an attack. [OBS1, KB4, KB5]

## Limitations

- The detector's conformal set contains only benign, which supports the decision, but no attack-specific features were observed. If the flow had shown unusual patterns (e.g., high packet rate, repeated queries), further analysis would be needed.
- The SHAP contributions do not indicate any deviation from normal behavior; all features are within expected ranges for DNS traffic.

## Recommended response

No action required. This flow is part of normal network operations and is consistent with benign background traffic.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r1563486: 13 features; off-benign: none |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted benign, set ['benign'], scores {'benign': 0.9934, 'bruteforce': 0.001897, 'dos': 0.00429, 'probe': 0.0002819, 'web': 0.0001244} |
| SHAP3 | explain_prediction | C7 | SHAP for benign (raw log-odds): service +1.892, byte_ratio +1.063, dst_bpp +0.9183, dst_port +0.7348, src_bpp +0.6629 |
| KB4 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB5 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 10/10
- claims flagged by the automatic check: 0/6
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

108.805 s, 6 llm calls, 4 tool calls, 8897 input / 765 output tokens, 2701.653 J package energy (2364.061 J above idle), peak rss 8094.2 MB
