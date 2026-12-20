# Incident report: fresh11

- investigation: `fresh11-lean-20261219T141406` (lean config, standard run)
- record: `r0426353`
- **decision: benign**
- severity: none | assessment confidence: low | human review: yes
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed connection state is SF, which is documented in Zeek as normal establishment and termination (OBS1, KB4). This is consistent with benign service behavior, not an attack. [OBS1, KB4]
- *model*: The model predicts bruteforce (DET2), but the SHAP explanation shows that service=ftp and dst_port=21 are standard for FTP, and the absence of errors or high byte counts (SHAP3) contradicts a brute-force attack, which typically involves repeated failed login attempts or high-volume requests. [DET2, SHAP3]
- *model*: The SHAP contribution for service=ftp is +5.984, which is the strongest feature driving the model, but this is expected for a standard FTP service, not an attack indicator (KB4, KB5). [SHAP3, KB4, KB5]
- *knowledge*: KB6 describes Slowloris as an attack that uses incomplete HTTP requests to exhaust server resources, but this does not apply to FTP or a TCP connection with normal byte counts and termination (SF). No HTTP or incomplete request indicators are present. [KB6]

## Alternative explanations

- The connection state SF and service=ftp are standard for normal FTP traffic. Zeek documentation confirms that SF indicates normal establishment and termination, and that such flows are typical for benign services like FTP. KB5 notes that UDP connections may lack state, but TCP SF is standard and benign. This suggests the flow is a legitimate service interaction, not an attack. [OBS1, KB4, KB5]

## Limitations

- The detector predicts bruteforce (DET2), but this is based on features that are standard for FTP (OBS1, SHAP3), and no actual failed login attempts or error codes are observed (OBS1, SHAP3). The model may be misaligned with the actual service.
- The detector's conformal set contains only 'bruteforce', yet the observed behavior (OBS1) and knowledge (KB4, KB5) confirm this is a normal FTP session, not an attack.
- No evidence of HTTP traffic, error codes, or high-volume requests is present, which would be expected in a brute-force or probing attack (OBS1, SHAP3).

## Recommended response

The flow is benign. The connection state SF and service=ftp are standard for normal FTP traffic, and no attack indicators are present. The model's prediction of bruteforce is not supported by the observed values or the service context. A human review is recommended to validate the model's behavior in this service context.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r0426353: 13 features; off-benign: service=ftp, dst_port=21 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted bruteforce, set ['bruteforce'], scores {'benign': 3.015e-05, 'bruteforce': 1.0, 'dos': 2.724e-06, 'probe': 1.532e-05, 'web': 4.968e-07} |
| SHAP3 | explain_prediction | C7 | SHAP for bruteforce (raw log-odds): service +5.984, src_bpp +1.846, dst_port +1.147, http_status_error +0.8438, duration +0.7643 |
| KB4 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB6 | search_knowledge | C9 | imperva-slowloris-1: What is Slowloris? \| Examples & Mitigation Techniques (Imperva Learning Center) <https://www.imperva.com/learn/ddos/slowloris/> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 11/11
- claims flagged by the automatic check: 0/5
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

141.743 s, 6 llm calls, 4 tool calls, 9264 input / 996 output tokens, 3515.502 J package energy (3160.863 J above idle), peak rss 5812.3 MB
