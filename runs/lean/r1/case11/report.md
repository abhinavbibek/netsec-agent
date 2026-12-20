# Incident report: case11

- investigation: `case11-lean-20261218T211801` (lean config, standard run)
- record: `r0442313`
- **decision: insufficient_evidence**
- severity: none | assessment confidence: low | human review: yes
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed service is ftp, which is a known benign service, and the connection state is SF, which is documented as normal in Zeek for both TCP and UDP connections. [OBS1, KB4]
- *model*: The model predicts bruteforce with a score of 1.0, but this is contradicted by the observed values and the benign nature of FTP traffic with SF state. [DET2, SHAP3]
- *model*: The SHAP contributions show strong positive impact from service=ftp (+6.083) and dst_port=21 (+1.177), which are features of legitimate FTP traffic, not attack indicators. [SHAP3]
- *knowledge*: The model's prediction of bruteforce is inconsistent with the benign service and connection state, and KB4 and KB5 confirm that SF and FTP are normal, not indicative of attack. [DET2, SHAP3, KB4, KB5]
- *knowledge*: KB6 describes Slowloris as an attack that uses incomplete HTTP requests and establishes multiple connections, but this does not apply to FTP or a single TCP flow with SF state. [KB6]

## Alternative explanations

- The observed connection state is SF, which Zeek documents as normal establishment and termination, consistent with legitimate FTP traffic. KB4 confirms that SF is benign and occurs in normal TCP connections, and KB5 notes that UDP connections with SF state are also normal, indicating no anomalous behavior. This supports a benign interpretation of the flow. [OBS1, KB4, KB5]

## Limitations

- The detector's prediction of bruteforce is not supported by the observed values, as FTP on port 21 with SF state is a normal benign flow.
- The model may be trained on attack data that includes FTP, leading to false positives, and SHAP contributions do not reflect real-world causality.
- No evidence of probing, high packet rate, or error responses (e.g., http_status_error=0) supports a DoS or web attack, and the flow duration and byte counts are normal.

## Recommended response

The flow is likely benign FTP traffic. The detector's prediction of bruteforce is not justified by the observed values or Zeek documentation. A human review is required to validate whether the flow is part of a larger attack pattern or a legitimate service interaction.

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
- cited evidence ids resolving: 13/13
- claims flagged by the automatic check: 0/6
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

139.918 s, 6 llm calls, 4 tool calls, 9300 input / 972 output tokens, 3466.779 J package energy (3032.653 J above idle), peak rss 6867.9 MB
