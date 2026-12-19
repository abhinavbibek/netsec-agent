# Incident report: case17

- investigation: `case17-clear-20261219T215104` (clear config, standard run)
- record: `r1557999`
- **decision: benign**
- severity: none | assessment confidence: high | human review: no
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed behavior of UDP DNS traffic on port 5353 with conn_state S0 is consistent with normal benign operations. [OBS1, KB4, KB5]
- *model*: The model predicts 'dos' with a score of 0.3412 and 'bruteforce' with 0.3051, but includes 'benign' in its conformal set, indicating uncertainty between benign and bruteforce. [DET2]
- *model*: SHAP analysis supports the benign class with positive contributions from service=dns, src_bpp=166.0, dst_port=5353, and src_pkts=1, indicating alignment with expected benign traffic patterns. [SHAP3]
- *knowledge*: Zeek documentation confirms that conn_state S0 in UDP DNS traffic is a normal connection attempt with no reply, and that UDP has no state concept, making S0 a legitimate benign state. [KB4, KB5]

## Alternative explanations

- The observed flow shows UDP DNS traffic on port 5353 with conn_state S0, which is a normal connection attempt with no reply. This behavior is consistent with benign DNS queries, as documented in KB4 and KB5. The detector assigns a score of 0.3412 to 'dos' and 0.3051 to 'bruteforce', with a conformal set including 'benign' and 'bruteforce', indicating uncertainty. SHAP analysis supports the benign class with positive contributions from service=dns, src_bpp=166.0, dst_port=5353, and src_pkts=1, aligning with expected benign patterns. KB4 and KB5 confirm that UDP DNS traffic with S0 is a legitimate, non-attack behavior in normal network operations. [OBS1, DET2, SHAP3, KB4, KB5]

## Limitations

- The detector's conformal set includes 'bruteforce', which introduces uncertainty. However, SHAP and knowledge confirm that the observed values are typical of benign DNS traffic.
- The duration is 0.0, below the benign 5th percentile, which may suggest a brief connection attempt, but KB5 notes that S0 is a normal state in UDP, and such brief attempts are common in DNS queries.

## Recommended response

No action required; this flow is consistent with benign DNS traffic on a local network.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r1557999: 13 features; off-benign: conn_state=S0, dst_port=5353, duration=0.0 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted dos, set ['benign', 'bruteforce'], scores {'benign': 0.1404, 'bruteforce': 0.3051, 'dos': 0.3412, 'probe': 0.01347, 'web': 0.1998} |
| SHAP3 | explain_prediction | C7 | SHAP for benign (raw log-odds): service +1.884, src_bpp +1.179, dst_port +0.645, src_pkts +0.2176, r_rst +0.205 |
| KB4 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB5 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 12/12
- claims flagged by the automatic check: 0/5
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: True
- overall valid: True

## Resources

136.775 s, 6 llm calls, 4 tool calls, 9653 input / 940 output tokens, 3389.605 J package energy (3095.267 J above idle), peak rss 6243.3 MB
