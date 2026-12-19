# Incident report: case12

- investigation: `case12-clear-20261219T213214` (clear config, standard run)
- record: `r1722260`
- **decision: insufficient_evidence**
- severity: none | assessment confidence: medium | human review: yes
- status: complete (stop: agent_done)

## Key findings

- *observed*: The flow exhibits normal TCP connection behavior with conn_state=SF and history=ShADTadtfF, which are common in benign traffic (84.4% of benign flows) and indicate a standard TCP handshake and termination. [OBS1, KB5]
- *model*: The model predicts the flow as 'web' with a score of 0.9981, significantly ahead of benign (0.00171), and the conformal set contains only 'web', indicating high confidence in this classification. [DET2]
- *model*: SHAP analysis shows strong positive contributions to the 'web' class from features such as src_bpp=255.4 (+2.964), is_GET_mthd=1 (+1.189), and dst_bytes=7520.0 (+0.6131), indicating typical web traffic patterns. The feature http_status_error=0 (-1.019) is negatively contributing, which is consistent with a successful request rather than an error-based attack. [SHAP3]
- *observed*: The presence of service=http and dst_port=80 is typical of web traffic and is consistent with a benign web service interaction, as noted in the background of OBS1. [OBS1]
- *model*: The model's prediction of 'web' is supported by the observed features and SHAP contributions, and the absence of any attack-specific indicators (e.g., high retransmission, port scans, or error spikes) suggests this is not a DoS, probe, or brute-force attack. [DET2, SHAP3]
- *knowledge*: KB4 and KB5 clarify that conn_state SF is normal and used in legitimate TCP connections, and that the history string ShADTadtfF reflects a standard TCP flow with data transfer and proper termination, which is not indicative of malicious behavior. [KB4, KB5]

## Alternative explanations

- The observed conn_state=SF and history=ShADTadtfF are consistent with normal TCP connection establishment and termination, as documented in KB5. KB4 notes that while SF is used in DNS over UDP, it is a TCP state, and the flow's service=http and proto=tcp align with web traffic. This suggests a benign web service interaction, such as a standard HTTP GET request, rather than an attack. [OBS1, KB4, KB5]

## Limitations

- The model's prediction of 'web' is not inherently an attack; web traffic is benign and common. The SHAP contributions do not indicate malicious intent but rather typical web behavior.
- The detector's conformal set contains only 'web', and no attack class (dos, probe, bruteforce) is present, which contradicts the decision of 'attack'. This discrepancy suggests a misalignment between model output and attack classification.
- Background services like DNS or NTP may appear in attack captures, but this flow has no signs of such services or anomalies, and the service=http is consistent with a benign web interaction.

## Recommended response

The flow is a legitimate web service interaction, and the decision to classify it as an attack is not supported by the evidence. The model and observations point to benign web traffic.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r1722260: 13 features; off-benign: none |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted web, set ['web'], scores {'benign': 0.00171, 'bruteforce': 1.098e-06, 'dos': 7.264e-05, 'probe': 6.703e-05, 'web': 0.9981} |
| SHAP3 | explain_prediction | C7 | SHAP for web (raw log-odds): src_bpp +2.964, r_data +1.191, is_GET_mthd +1.189, http_status_error -1.019, http_trans_depth +0.7209 |
| KB4 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB5 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB6 | search_knowledge | C9 | zeek-conn-3: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – history field letters (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 12/12
- claims flagged by the automatic check: 0/7
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

338.058 s, 7 llm calls, 4 tool calls, 13062 input / 2042 output tokens, 8359.692 J package energy (6803.045 J above idle), peak rss 6157.5 MB
