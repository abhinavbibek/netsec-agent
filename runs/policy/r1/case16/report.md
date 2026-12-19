# Incident report: case16

- investigation: `case16-policy-20261219T162811` (policy config, standard run)
- record: `r1572342`
- **decision: insufficient_evidence**
- severity: none | assessment confidence: medium | human review: yes
- status: complete (stop: agent_done)

## Key findings

- *model*: The detector predicts a dos attack with a score of 0.6814, and a conformal set of ['benign', 'dos'], indicating uncertainty. [DET1]
- *model*: The model attributes a strong positive contribution to dos via conn_state=RSTO (+1.544), which is a known TCP state in DoS attacks, but also shows a negative contribution from duration (-1.118) and src_bpp (-0.632). [SHAP2]
- *model*: When features are reset to benign medians, the dos score increases to 0.9983, indicating the prediction is robust and not easily overturned by benign-like values. [CF3]
- *observed*: The observed src_bpp=46.0 is below the benign p05 (median 150.0) and is in the 2.8 percentile of benign flows, suggesting anomalous behavior, but this is not sufficient to confirm an attack. [OBS7]
- *knowledge*: The connection state RSTO occurs in only 2.39% of benign flows, indicating it is rare in normal traffic, but KB6 clarifies that UDP has no TCP state, and port 443 is HTTPS, not DNS, so this state is not a sign of a benign service. [OBS7, KB4, KB5, KB6]

## Alternative explanations

- The flow has duration=0.1874, src_bytes=0.0, dst_bytes=0.0, src_pkts=4, dst_pkts=2, and dst_port=443. These values are within normal ranges, and the connection state RSTO occurs in only 2.39% of benign flows. The service on port 443 is HTTPS, a common benign service. KB6 notes that DNS over UDP uses no TCP state, but port 443 is not DNS. This suggests the flow may be a legitimate, minimal HTTPS connection terminated early, possibly due to a client-side timeout or misconfiguration, not an attack. [OBS7, KB6]

## Limitations

- The flow has minimal data transfer (src_bytes=0.0, dst_bytes=0.0), which may indicate a benign connection termination, but the detector's conformal set includes both benign and dos, and the model remains confident in dos.
- The feature src_bpp=46.0 is below the benign p05, but the benign reference distribution is not fully defined for this flow, and the value may be due to a client-side issue rather than an attack.
- The connection state RSTO is valid in DoS attacks, but its occurrence in a minimal HTTPS flow on port 443 is not typical of known attack patterns and may reflect a benign service interruption.

## Recommended response

Human review is required to determine whether the RSTO and low src_bpp are due to a legitimate client-side issue or a DoS attack. Without additional context (e.g., source IP, full session history, or traffic pattern), the evidence is insufficient to classify this flow definitively.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| DET1 | run_detector | C3 | lgbm-5c-c170d7ef predicted dos, set ['benign', 'dos'], scores {'benign': 0.318, 'bruteforce': 0.0001244, 'dos': 0.6814, 'probe': 0.0004647, 'web': 2.362e-05} |
| SHAP2 | explain_prediction | C5 | SHAP for dos (raw log-odds): conn_state +1.544, duration -1.118, src_bpp -0.632, src_pkts -0.2152, o_rst +0.1582 |
| CF3 | what_if | C7 | {"record_id": "r1572342", "reset_to_benign_median": ["duration", "src_bpp", "src_pkts", "o_rst", "src_ip_bytes"], "class_before": "dos", "score_before": 0.6814, "class_after": "dos", "score_after": 0.9983, "flipped": false} |
| KB4 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | zeek-conn-3: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – history field letters (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB6 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| OBS7 | inspect_traffic | C15 | r1572342: 9 features; off-benign: src_bpp=46.0 |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 10/10
- claims flagged by the automatic check: 0/6
- failed tool calls kept in trace: 1
- follow-up on ambiguous conformal set: True
- overall valid: True

## Resources

253.798 s, 9 llm calls, 6 tool calls, 17831 input / 1583 output tokens, 6283.973 J package energy (5742.947 J above idle), peak rss 5824.6 MB
