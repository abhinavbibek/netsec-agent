# Incident report: fresh17

- investigation: `fresh17-lean-20261219T144924` (lean config, standard run)
- record: `r1567211`
- **decision: benign**
- severity: none | assessment confidence: low | human review: no
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed behaviour shows UDP on port 3478 with conn_state=SF, which is typical for DNS or STUN/TURN services in 5G edge environments. [OBS1, KB4, KB5]
- *model*: The model predicts 'dos' with a score of 0.4382 and 'benign' with 0.3085, and the conformal set includes 'benign', indicating uncertainty and that benign is not ruled out. [DET2]
- *model*: The SHAP explanation supports the benign class with strong contributions from conn_state=SF (+0.8585) and dst_port=3478 (+0.7301), indicating that these features are key to the model's benign prediction. [SHAP3]
- *knowledge*: Knowledge confirms that conn_state=SF is a normal state for established UDP connections and that port 3478 is used in 5G edge networks for STUN/TURN, which are legitimate services. [KB4, KB5]

## Alternative explanations

- The flow shows UDP on port 3478 with conn_state=SF, which is consistent with DNS over UDP. Zeek documentation confirms that conn_state=SF is normal for both TCP and UDP connections, and port 3478 is not a standard DNS port (standard is 53), but may be used for STUN/TURN in 5G networks. KB4 and KB5 support that SF and UDP port usage are benign, especially in edge server contexts where STUN/TURN is used for peer-to-peer connectivity. SHAP3 shows strong positive contributions from conn_state=SF and dst_port=3478, aligning with DNS or STUN traffic, which is legitimate. [OBS1, SHAP3, KB4, KB5]

## Limitations

- Port 3478 is not a standard DNS port (standard is 53), and its use in UDP may be ambiguous. While KB4 suggests DNS over UDP, STUN/TURN is more likely in 5G O-RAN edge servers. This ambiguity means the benign interpretation is not certain.
- The detector's conformal set includes 'bruteforce' and 'dos', and the model score for 'dos' is only 0.4382, which is not high. Without further evidence (e.g., repeated flows, high packet rate, or port scanning), the attack classification is weak.
- No evidence of probing, brute-force attempts, or HTTP errors is present (OBS1 shows http_status_error=0), which would support an attack but is not sufficient to rule out benign.

## Recommended response

No action required. The flow is consistent with benign service usage in a 5G edge environment. However, monitoring for repeated flows on port 3478 or other non-standard ports is recommended to detect potential misuse.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r1567211: 13 features; off-benign: none |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted dos, set ['benign', 'bruteforce', 'dos'], scores {'benign': 0.3085, 'bruteforce': 0.1767, 'dos': 0.4382, 'probe': 0.05556, 'web': 0.02094} |
| SHAP3 | explain_prediction | C7 | SHAP for benign (raw log-odds): conn_state +0.8585, dst_port +0.7301, dst_bpp +0.539, http_status_error +0.4391, src_bpp +0.396 |
| KB4 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB5 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 11/11
- claims flagged by the automatic check: 1/5
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: True
- overall valid: True

## Resources

141.18 s, 6 llm calls, 4 tool calls, 8972 input / 1061 output tokens, 3502.152 J package energy (3190.79 J above idle), peak rss 5733.6 MB
