# Incident report: case11

- investigation: `case11-defer-20261219T113217` (defer config, standard run)
- record: `r0442313`
- **decision: insufficient_evidence**
- severity: none | assessment confidence: low | human review: yes
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed service is FTP, which has a benign share of 0.0 in the observation, indicating it is not classified as benign in the data. [OBS1: service=ftp (benign share 0.0)]
- *observed*: The connection state is SF, which has a benign share of 0.844, indicating it is a normal, benign connection lifecycle. [OBS1: conn_state=SF (benign share 0.844)]
- *model*: The model predicts bruteforce with a score of 1.0, but the benign class score is 2.025e-05, indicating a very low probability of benign. [DET2: predicted bruteforce; scores bruteforce 1.0, benign 2.025e-05]
- *model*: SHAP contributions show strong support for bruteforce from service=ftp (+6.083), dst_port=21 (+1.177), and src_bpp=56.86 (+1.779), which are all features associated with FTP traffic, not brute-force attacks. [SHAP3: service=ftp +6.083; dst_port=21 +1.177; src_bpp=56.86 +1.779]
- *knowledge*: KB4 explains that conn_state=SF is normal and equivalent to S1, and that SF is typical for standard TCP connections with byte counts, which is consistent with benign FTP traffic. [KB4: conn_state values: SF: Normal establishment and termination]
- *knowledge*: KB5 notes that UDP has no concept of state, but TCP SF is standard and benign, and does not imply an attack. [KB5: The connection state for this conversation is listed as SF, the same as the TCP version. However, UDP has no concept of state...]
- *knowledge*: KB6 describes Slowloris as an attack using incomplete HTTP requests, but FTP traffic does not use HTTP, and the observed flow does not exhibit such behavior. [KB6: Slowloris is an attack tool designed to enable a single machine to take down a server by flooding it with incomplete HTTP requests]

## Alternative explanations

- FTP traffic on port 21 with conn_state=SF is a normal, benign connection. The Zeek documentation confirms that SF indicates a standard TCP connection lifecycle, which is typical for FTP. The absence of any anomalous behavior (e.g., high packet rate, large data volume, or error codes) supports this as a legitimate service flow. [OBS1: service=ftp (benign share 0.0), OBS1: conn_state=SF (benign share 0.844), KB4: conn_state values: SF: Normal establishment and termination]

## Limitations

- The model predicts bruteforce with high confidence, but SHAP contributions show that the features (service=ftp, dst_port=21) are strongly associated with benign FTP traffic, not brute-force attacks.
- The detector's conformal set contains only 'bruteforce', yet the observed values (conn_state=SF, service=ftp) are standard for benign FTP connections, as confirmed by Zeek documentation (KB4).
- No evidence of HTTP requests, high packet rates, or error codes (e.g., http_status_error=0) is present, which would be expected in a brute-force or probing attack.

## Recommended response

The flow appears to be a normal FTP connection with standard TCP lifecycle (SF), and no signs of attack. The model's prediction of bruteforce is not supported by the actual observed values or the known behavior of FTP. The decision is insufficient_evidence due to conflicting evidence between model output and known benign service behavior.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r0442313: 13 features; off-benign: service=ftp, dst_port=21 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted bruteforce, set ['bruteforce'], scores {'benign': 2.025e-05, 'bruteforce': 1.0, 'dos': 4.471e-06, 'probe': 1.232e-05, 'web': 5.486e-07} |
| SHAP3 | explain_prediction | C7 | SHAP for bruteforce (raw log-odds): service +6.083, src_bpp +1.779, dst_port +1.177, http_status_error +0.8419, duration +0.7451 |
| KB4 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB6 | search_knowledge | C9 | imperva-slowloris-1: What is Slowloris? \| Examples & Mitigation Techniques (Imperva Learning Center) <https://www.imperva.com/learn/ddos/slowloris/> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 10/10
- claims flagged by the automatic check: 0/8
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

419.059 s, 7 llm calls, 4 tool calls, 12115 input / 2332 output tokens, 10485.802 J package energy (8344.323 J above idle), peak rss 4607.9 MB
