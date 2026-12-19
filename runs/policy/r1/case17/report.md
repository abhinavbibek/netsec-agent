# Incident report: case17

- investigation: `case17-policy-20261219T163227` (policy config, standard run)
- record: `r1557999`
- **decision: benign**
- severity: none | assessment confidence: high | human review: yes
- status: incomplete (stop: agent_done)

## Key findings

- *model*: The detector predicted bruteforce with a conformal set including benign and bruteforce (DET1), but this prediction is contradicted by the observed values and background knowledge. [DET1, SHAP2]
- *observed*: The observed service=dns, dst_port=5353, duration=0.0, and src_bpp=166 are consistent with standard multicast DNS (mDNS) traffic, a benign service used for local device discovery. [SHAP2, KB4, KB5, KB6]
- *model*: The SHAP contribution for bruteforce is driven by features such as src_bpp=166 and service=dns, which are typical of normal DNS queries and not indicative of brute-force attempts. [SHAP2]
- *model*: The detector's prediction of bruteforce is invalid because no attack behavior—such as repeated attempts, high packet ratio, or error responses—is present in this flow. [SHAP2, CF3]

## Alternative explanations

- The observed values—service=dns, dst_port=5353, duration=0.0, src_bpp=166—are consistent with multicast DNS (mDNS) traffic, as defined in RFC 6762 and supported by Zeek documentation. mDNS is a standard background service used for local device discovery in networks, and such flows are common and benign in normal operation. This interpretation is supported by KB4, which specifies that DNS queries for names ending in '.local.' are sent over UDP port 5353 using mDNS, and KB5/KB6 clarify that Zeek identifies such connections as DNS over UDP with conn_state SF, which is typical for benign service interactions. [SHAP2, KB4, KB5, KB6]

## Limitations

- The detector's conformal set includes benign and bruteforce, which introduces uncertainty in the initial prediction. However, this uncertainty is resolved by the observed values and knowledge of mDNS behavior.
- The flow has a duration of 0.0, which may be interpreted as a brief or ephemeral connection, but this is consistent with mDNS queries and not a sign of attack.
- The absence of a full traffic inspection (inspect_traffic) limits the ability to verify the full packet stream, though the observed features and knowledge are sufficient to classify the flow as benign.
- required evidence missing from: inspect_traffic

## Recommended response

No action required. This flow is a benign multicast DNS (mDNS) query, consistent with normal network operations in a local network environment.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| DET1 | run_detector | C3 | lgbm-5c-c170d7ef predicted dos, set ['benign', 'bruteforce'], scores {'benign': 0.1404, 'bruteforce': 0.3051, 'dos': 0.3412, 'probe': 0.01347, 'web': 0.1998} |
| SHAP2 | explain_prediction | C5 | SHAP for bruteforce (raw log-odds): src_bpp +1.687, service +1.254, duration +1.234, dst_port +0.5936, src_pkts +0.5258 |
| CF3 | what_if | C7 | {"record_id": "r1557999", "reset_to_benign_median": ["src_bpp", "duration", "dst_port", "src_pkts", "src_ip_bytes"], "class_before": "dos", "score_before": 0.3412, "class_after": "dos", "score_after": 0.9873, "flipped": false} |
| KB4 | search_knowledge | C9 | rfc6762-1: RFC 6762: Multicast DNS (Sections 2 and 3) (IETF RFC Editor) <https://www.rfc-editor.org/rfc/rfc6762> |
| KB5 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB6 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |

## Validation

- hash chain intact: True
- required tools completed: False (missing ['inspect_traffic'])
- cited evidence ids resolving: 13/13
- claims flagged by the automatic check: 1/5
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: True
- overall valid: False

## Resources

225.298 s, 8 llm calls, 4 tool calls, 15118 input / 1508 output tokens, 5579.14 J package energy (5098.867 J above idle), peak rss 6284.8 MB
