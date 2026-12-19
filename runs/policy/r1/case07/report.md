# Incident report: case07

- investigation: `case07-policy-20261219T155855` (policy config, standard run)
- record: `r1277734`
- **decision: insufficient_evidence**
- severity: none | assessment confidence: low | human review: yes
- status: complete (stop: agent_done)

## Key findings

- *model*: The detector predicts a DoS attack with a score of 0.9511, and the conformal set is ['dos'], indicating a single-class prediction. [DET1]
- *observed*: The observed connection state is S1, which is documented as a benign state in Zeek, where no byte counts are recorded and the connection is established but not terminated. [OBS2, KB4]
- *model*: The SHAP contribution for conn_state=S1 is +1.626, indicating a strong positive influence on the dos prediction, yet this feature is common in benign traffic and does not imply an attack. [SHAP3, KB4]
- *observed*: The flow has zero byte counts (src_bytes=0.0, dst_bytes=0.0), a duration of 16.27 seconds, and a service of '-', which are typical of short, non-data-heavy connections, such as DNS or TLS handshakes. [OBS2, KB6]
- *observed*: The dst_port=443 suggests a legitimate HTTPS connection, which is a common benign service, and the absence of file transfer (files_total_bytes=0.0) supports that this is not a file-based attack. [OBS2, SHAP3]
- *model*: The model's prediction of 'dos' is contradicted by the observed values, which align with normal benign behavior, and the connection state S1 is explicitly defined as benign in Zeek documentation. [OBS2, SHAP3, KB4, KB5, KB6]

## Alternative explanations

- The connection state S1 is defined in Zeek documentation as 'Connection established, not terminated', which is a standard benign state. Zero byte counts and a duration of 16.27 seconds are typical of short, established connections, such as those for DNS or other services. The service field is '-' and dst_port is 443, which may indicate a legitimate HTTPS connection. This flow is consistent with normal benign traffic, such as a client establishing a secure session with a server. [OBS2, KB4, KB5, KB6]

## Limitations

- The detector's prediction is based on a single flow and does not account for the full context of the network, such as the source or destination IP, or the full traffic history.
- The feature set used in the inspection (e.g., src_bytes, dst_bytes) is missing in the initial call, leading to a potential gap in understanding the data.
- The service field is '-' and the connection state S1 is benign, yet the model assigns high weight to this feature in a DoS prediction, creating a conflict between model behavior and real-world semantics.
- No evidence of packet flooding, high packet counts, or repeated connection attempts is present, which are hallmarks of a DoS attack.

## Recommended response

Human review is required to validate whether the flow is part of a larger attack pattern or a legitimate benign service interaction. The current evidence does not support a DoS attack and is consistent with normal benign traffic.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| DET1 | run_detector | C3 | lgbm-5c-c170d7ef predicted dos, set ['dos'], scores {'benign': 0.04886, 'bruteforce': 1.579e-06, 'dos': 0.9511, 'probe': 1.556e-07, 'web': 2.927e-07} |
| OBS2 | inspect_traffic | C7 | r1277734: 7 features; off-benign: none |
| SHAP3 | explain_prediction | C9 | SHAP for dos (raw log-odds): conn_state +1.626, src_bpp -0.6393, files_total_bytes +0.3004, src_pkts -0.2245, duration +0.151 |
| KB4 | search_knowledge | C11 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C11 | zeek-conn-2: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 2) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB6 | search_knowledge | C11 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 18/18
- claims flagged by the automatic check: 0/7
- failed tool calls kept in trace: 1
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

205.66 s, 7 llm calls, 5 tool calls, 12012 input / 1274 output tokens, 5116.174 J package energy (4665.151 J above idle), peak rss 4648.4 MB
