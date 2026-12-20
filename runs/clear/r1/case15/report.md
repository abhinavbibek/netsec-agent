# Incident report: case15

- investigation: `case15-clear-20261219T214351` (clear config, standard run)
- record: `r0705627`
- **decision: attack**, suspected class **web**
- severity: none | assessment confidence: medium | human review: yes
- status: complete (stop: agent_done)

## Key findings

- *observed*: The flow exhibits an HTTP status error value of 1, which is above the benign 95th percentile (median 0.0, pct 100.0), indicating anomalous behavior in a web service context. [OBS1]
- *model*: The model predicts the class 'web' with a score of 1.0, significantly ahead of benign (2.757e-07), and the conformal set contains only 'web', indicating high confidence in the prediction. [DET2]
- *model*: The SHAP explanation shows strong positive contributions to the 'web' class, including http_status_error=1 (+5.011), files_total_bytes=459.0 (+2.137), and src_bpp=77.0 (+1.147), indicating that these features are driving the model toward a web classification. [SHAP3]
- *knowledge*: The Zeek conn_state=SF indicates normal establishment and termination, which is consistent with benign web traffic and is not indicative of an attack, as per KB4. [OBS1, KB4]
- *knowledge*: The presence of an HTTP status error in a TCP HTTP flow is common in normal web interactions, such as when a client requests a resource that does not exist or is misrouted, as supported by KB4 and KB5. [OBS1, KB4, KB5]
- *knowledge*: KB6 describes Slowloris as an attack that establishes multiple connections with incomplete HTTP requests, but this flow has a single connection (src_pkts=6, dst_pkts=5) and a normal termination (SF), which does not match the behavior of Slowloris or other DoS/probing attacks. [KB6]

## Alternative explanations

- The observed conn_state=SF and http_status_error=1 are common in normal web traffic. Zeek documentation confirms that SF indicates normal establishment and termination, and HTTP status errors are typical in web service interactions. KB5 notes that UDP traffic with SF state is common in DNS, but this flow is TCP and HTTP, so the state is consistent with benign web service behavior. [OBS1, KB4, KB5]

## Limitations

- The HTTP status error is common in benign web traffic and may not indicate an attack. The model's prediction of 'web' is strong, but the feature values (e.g., http_status_error=1) are not uniquely indicative of malicious activity.
- The flow has no signs of DoS, probing, or brute-force activity (e.g., high packet rate, repeated port scans, or large payload sizes), and the connection state (SF) is normal, which contradicts typical attack patterns.
- The evidence does not include any traffic volume, rate, or timing anomalies that would support a DoS or probing attack. The duration (0.155s) and packet counts are within normal ranges.

## Recommended response

The flow is classified as a web attack due to the model's prediction and the presence of an HTTP status error. However, this is likely a benign web service interaction with a client error. The decision is made with medium confidence due to conflicting evidence and lack of attack-specific indicators. Human review is required to confirm whether the HTTP status error is part of normal operation or indicates a real attack.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r0705627: 13 features; off-benign: http_status_error=1 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted web, set ['web'], scores {'benign': 2.757e-07, 'bruteforce': 4.052e-09, 'dos': 1.585e-07, 'probe': 7.922e-09, 'web': 1.0} |
| SHAP3 | explain_prediction | C7 | SHAP for web (raw log-odds): http_status_error +5.011, files_total_bytes +2.137, src_bpp +1.147, byte_ratio +0.94, duration +0.8098 |
| KB4 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB6 | search_knowledge | C9 | imperva-slowloris-1: What is Slowloris? \| Examples & Mitigation Techniques (Imperva Learning Center) <https://www.imperva.com/learn/ddos/slowloris/> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 12/12
- claims flagged by the automatic check: 1/7
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

176.843 s, 6 llm calls, 4 tool calls, 10157 input / 1178 output tokens, 4383.127 J package energy (4002.565 J above idle), peak rss 5389.9 MB
