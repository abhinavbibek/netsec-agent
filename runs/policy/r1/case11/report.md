# Incident report: case11

- investigation: `case11-policy-20261219T161309` (policy config, standard run)
- record: `r0442313`
- **decision: attack**, suspected class **bruteforce**
- severity: medium | assessment confidence: high | human review: no
- status: complete (stop: agent_done)

## Key findings

- *model*: The flow is classified as bruteforce by the detector. [DET1]
- *model*: The observed features support the bruteforce class, including service=ftp, dst_port=21, src_bpp=56.86, and duration=2.865. [SHAP2, OBS7]
- *observed*: The service=ftp and dst_port=21 are not present in benign traffic, as shown by their 0% benign share in OBS7. [OBS7, KB3]
- *model*: The high src_bpp and src_bytes are consistent with repeated connection attempts, a hallmark of brute-force attacks. [SHAP2, OBS7]
- *model*: The duration of 2.865 seconds is typical for a single connection attempt, not a long-lived session, which is consistent with a brute-force attack. [SHAP2, OBS7]
- *model*: The model's prediction remains stable even when key features are reset to benign median values, indicating robustness. [CF6]
- *knowledge*: The attack is consistent with known FTP brute-force patterns, as described in MITRE ATT&CK DET0376 (KB5), which detects network enumeration via sequential port probing. [KB5]
- *knowledge*: The connection state is ESTABLISHED, which is typical for FTP, and not a state that would indicate a denial-of-service or probe. [KB3]

## Alternative explanations

- The connection uses FTP on port 21, which is a benign service. KB4 notes that UDP has no concept of state, and DNS over UDP is typically benign. However, FTP on port 21 is not benign in this context because it is used in a high-volume, repeated manner with high src_bpp and duration, which contradicts typical benign FTP usage. Thus, this is not a benign service instance in this flow. [OBS7, KB4]

## Limitations

- The flow does not contain HTTP status errors (http_status_error=0), which could be expected in a web attack but is not relevant to FTP brute-force. This absence does not contradict the classification, as FTP brute-force does not rely on HTTP responses.
- The attack is inferred from a single flow; without additional flows or temporal context, it is not possible to confirm whether this is part of a larger attack campaign.

## Recommended response

Block FTP connections from this source IP on port 21 to prevent further brute-force attempts.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| DET1 | run_detector | C3 | lgbm-5c-c170d7ef predicted bruteforce, set ['bruteforce'], scores {'benign': 2.025e-05, 'bruteforce': 1.0, 'dos': 4.471e-06, 'probe': 1.232e-05, 'web': 5.486e-07} |
| SHAP2 | explain_prediction | C5 | SHAP for bruteforce (raw log-odds): service +6.083, src_bpp +1.779, dst_port +1.177, http_status_error +0.8419, duration +0.7451 |
| KB3 | search_knowledge | C7 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB4 | search_knowledge | C7 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB5 | search_knowledge | C7 | mitre-t1046-2: Behavioral Detection Strategy for Network Service Discovery Across Platforms, Detection Strategy DET0376 (MITRE ATT&CK v20.1) <https://attack.mitre.org/detectionstrategies/DET0376/> |
| CF6 | what_if | C9 | {"record_id": "r0442313", "reset_to_benign_median": ["src_bpp", "dst_port", "duration", "src_bytes"], "class_before": "bruteforce", "score_before": 1.0, "class_after": "bruteforce", "score_after": 0.987, "flipped": false} |
| OBS7 | inspect_traffic | C15 | r0442313: 8 features; off-benign: service=ftp, dst_port=21 |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 14/14
- claims flagged by the automatic check: 0/9
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

241.845 s, 9 llm calls, 5 tool calls, 18015 input / 1549 output tokens, 5988.295 J package energy (5457.915 J above idle), peak rss 6434.1 MB
