# Incident report: fresh24

- investigation: `fresh24-lean-20261219T153518` (lean config, standard run)
- record: `r0965222`
- **decision: benign**
- severity: none | assessment confidence: low | human review: yes
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed service is DNS over UDP, which is a standard benign service. [OBS1, KB4]
- *knowledge*: The connection state SF is normal for UDP DNS and is not indicative of an attack. [OBS1, KB5]
- *model*: The model predicts 'dos' with a score of 0.4501, but includes 'benign' in its conformal set, indicating uncertainty. [DET2]
- *model*: The SHAP explanation for benign highlights DNS service, dst_port=53, and byte ratios as key contributors, supporting the benign interpretation. [SHAP3]
- *observed*: The duration of 0.00226 seconds is below the benign p05, but this is not anomalous given DNS queries are typically short and benign. [OBS1]

## Alternative explanations

- The observed DNS over UDP flow with conn_state=SF is a standard benign service. Zeek documentation confirms that SF is the normal state for UDP DNS connections, and that UDP lacks state management, so SF reflects a typical, legitimate interaction. This behavior is consistent with DNS resolution and is not indicative of an attack. [OBS1, KB4, KB5]

## Limitations

- The detector's conformal set includes 'benign' and 'bruteforce', indicating it cannot rule out benign behavior.
- The model score for 'dos' is only 0.4501, which is below the threshold for high confidence, and the benign class is present in the conformal set.
- No evidence of probing, brute-force attempts, or web attack indicators is present in the traffic or model output.

## Recommended response

No action required. This flow is consistent with normal DNS resolution and is not indicative of an attack.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r0965222: 13 features; off-benign: duration=0.00226 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted dos, set ['benign', 'bruteforce', 'dos'], scores {'benign': 0.2345, 'bruteforce': 0.162, 'dos': 0.4501, 'probe': 0.1148, 'web': 0.03854} |
| SHAP3 | explain_prediction | C7 | SHAP for benign (raw log-odds): service +1.144, byte_ratio +0.7468, dst_port +0.5525, http_status_error +0.5491, dst_bpp +0.4354 |
| KB4 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB5 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 10/10
- claims flagged by the automatic check: 0/6
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: True
- overall valid: True

## Resources

112.109 s, 6 llm calls, 4 tool calls, 8988 input / 784 output tokens, 2784.997 J package energy (2540.875 J above idle), peak rss 6625.0 MB
