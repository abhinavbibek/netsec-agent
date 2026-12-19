# Incident report: fresh10

- investigation: `fresh10-policy-20261219T141002` (policy config, standard run)
- record: `r0444056`
- **decision: attack**, suspected class **bruteforce**
- severity: medium | assessment confidence: medium | human review: no
- status: complete (stop: agent_done)

## Key findings

- *model*: The detector predicts a bruteforce attack with high confidence, as evidenced by DET1: bruteforce 1.0, benign 1.421e-05, dos 1.281e-05; conformal set ['bruteforce']. [DET1]
- *model*: The SHAP contribution shows a strong positive impact from service=ssh (+5.985) and dst_port=22 (+0.6477), which are key indicators of SSH brute-force attempts. The feature src_bpp=169.9 (+1.913) and duration=7.83 (+0.5377) are consistent with repeated login attempts, while files_total_bytes=0.0 (+0.3781) indicates no file transfer, typical of credential guessing. [SHAP2]
- *observed*: The observed values show service=ssh (benign share 2e-05), dst_port=22 (benign share 0.0), and conn_state=SF (benign share 0.844). The negligible benign share for dst_port=22 indicates it is atypical and consistent with an SSH attack, while the high benign share for conn_state=SF aligns with normal SSH session behavior. [OBS9, KB3, KB4, KB5]
- *knowledge*: The attack is interpreted as a brute-force attempt on SSH (port 22) based on MITRE ATT&CK T1110.001, which describes password guessing attacks using common credentials, and KB6 confirms that such attacks target SSH services. [KB6]
- *observed*: The presence of a service=ssh and dst_port=22 with no HTTP status error (http_status_error=0) and no file transfer (files_total_bytes=0.0) is consistent with a login attempt rather than a data transfer or web service interaction. [SHAP2, OBS9]

## Alternative explanations

- The connection state SF is documented as normal for SSH sessions in Zeek, and UDP-based DNS connections also show SF. This suggests that the observed conn_state=SF is consistent with benign service behavior, such as DNS or SSH, and does not inherently indicate an attack. The absence of a payload or error in the flow may reflect a normal connection rather than an attack. [KB4, KB5]

## Limitations

- The connection state SF is common in benign traffic (benign share 0.844), and the absence of a payload or error may reflect a normal SSH session rather than an attack. This creates a potential ambiguity between a benign SSH connection and a brute-force attempt.
- The detector's conformal set contains only one class (bruteforce), but the observed values for service and port are not uniquely tied to attacks—other benign services may use SSH or port 22 in normal operations. Without additional traffic context (e.g., multiple flows or volume), the attack is inferred from a single flow.

## Recommended response

Block SSH access from the source IP (169.9) on port 22 to prevent further brute-force attempts. Monitor for repeated attempts and consider rate limiting or authentication hardening.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| DET1 | run_detector | C3 | lgbm-5c-c170d7ef predicted bruteforce, set ['bruteforce'], scores {'benign': 1.421e-05, 'bruteforce': 1.0, 'dos': 1.281e-05, 'probe': 5.289e-06, 'web': 8.883e-07} |
| SHAP2 | explain_prediction | C5 | SHAP for bruteforce (raw log-odds): service +5.985, src_bpp +1.913, http_status_error +0.8067, src_bytes +0.7483, dst_port +0.6477 |
| KB3 | search_knowledge | C7 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB4 | search_knowledge | C7 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB5 | search_knowledge | C7 | zeek-conn-3: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – history field letters (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB6 | search_knowledge | C9 | mitre-t1110.001-1: Brute Force: Password Guessing, Sub-technique T1110.001 (MITRE ATT&CK v20.1) <https://attack.mitre.org/techniques/T1110/001/> |
| KB7 | search_knowledge | C9 | mitre-t1046-1: Network Service Discovery, Technique T1046 (MITRE ATT&CK v20.1) <https://attack.mitre.org/techniques/T1046/> |
| KB8 | search_knowledge | C9 | mitre-t1499.002-1: Endpoint Denial of Service: Service Exhaustion Flood, Sub-technique T1499.002 (MITRE ATT&CK v20.1) <https://attack.mitre.org/techniques/T1499/002/> |
| OBS9 | inspect_traffic | C13 | r0444056: 8 features; off-benign: service=ssh, dst_port=22 |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 11/11
- claims flagged by the automatic check: 0/6
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

241.876 s, 8 llm calls, 5 tool calls, 15976 input / 1334 output tokens, 5990.191 J package energy (5385.02 J above idle), peak rss 5356.2 MB
