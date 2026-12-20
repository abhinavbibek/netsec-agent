# Incident report: case12

- investigation: `case12-lean-20261218T212513` (lean config, standard run)
- record: `r1722260`
- **decision: insufficient_evidence**
- severity: none | assessment confidence: low | human review: yes
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed service is http, with a benign share of 0.476 in OBS1, and conn_state=SF, which has a benign share of 0.844 in OBS1. [OBS1]
- *model*: The model predicts 'web' with a score of 0.9981, and the conformal set is ['web'], with a benign score of 0.00171 and a DOS score of 7.264e-05. [DET2]
- *model*: The SHAP explanation shows that src_bpp=255.4 contributes +2.964 to the web prediction, and is_GET_mthd=1 contributes +1.189, both of which are consistent with normal HTTP traffic. [SHAP3]
- *knowledge*: Zeek documentation (KB4) confirms that conn_state=SF indicates normal establishment and termination, which is typical of benign HTTP connections. [KB4]
- *knowledge*: KB5 describes Slowloris as an attack using incomplete HTTP requests, which would not exhibit a GET method or normal byte counts, contradicting the observed features. [KB5]
- *knowledge*: KB6 notes that UDP connections show SF but lack state, and that DNS over UDP is a benign service, suggesting that SF in HTTP is not inherently malicious. [KB6]

## Alternative explanations

- The conn_state=SF and service=http combination is consistent with normal HTTP traffic. Zeek documentation confirms that SF indicates normal establishment and termination of a TCP connection, and that such state is observed in benign HTTP flows. UDP connections, while stateless, also show SF in the context of DNS, suggesting that HTTP connections with SF are not inherently anomalous. [OBS1, KB4, KB6]
- The model predicts 'web' with a score of 0.9981, driven by features such as src_bpp=255.4 (+2.964), is_GET_mthd=1 (+1.189), and http_trans_depth=2 (+0.7209). However, KB5 describes Slowloris as an attack that uses incomplete HTTP requests to exhaust server resources. The presence of a GET method and normal byte counts contradicts this, as Slowloris typically sends incomplete requests. Thus, the model's prediction may be misaligned with actual behavior. [DET2, SHAP3, KB5]

## Limitations

- The model predicts 'web' with high confidence, but the features (e.g., is_GET_mthd=1, normal byte counts) are consistent with benign HTTP traffic, not an attack.
- The detector's conformal set contains only 'web', and benign is excluded, yet the observed values align with normal service behavior.
- No evidence of DoS, probing, or brute-force activity is present in the flow record (e.g., no error codes, no high packet ratio, no unusual duration).

## Recommended response

The flow record shows no signs of actual attack behavior. The model's prediction of 'web' is likely due to the presence of HTTP service and normal traffic patterns. Given the absence of anomalous features and the support from Zeek documentation, the case is not confirmed as an attack. A human review is required to validate whether the model's classification is justified by actual malicious behavior.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r1722260: 13 features; off-benign: none |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted web, set ['web'], scores {'benign': 0.00171, 'bruteforce': 1.098e-06, 'dos': 7.264e-05, 'probe': 6.703e-05, 'web': 0.9981} |
| SHAP3 | explain_prediction | C7 | SHAP for web (raw log-odds): src_bpp +2.964, r_data +1.191, is_GET_mthd +1.189, http_status_error -1.019, http_trans_depth +0.7209 |
| KB4 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | imperva-slowloris-1: What is Slowloris? \| Examples & Mitigation Techniques (Imperva Learning Center) <https://www.imperva.com/learn/ddos/slowloris/> |
| KB6 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 12/12
- claims flagged by the automatic check: 0/8
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

166.203 s, 6 llm calls, 4 tool calls, 9303 input / 1200 output tokens, 4116.841 J package energy (3601.157 J above idle), peak rss 7759.7 MB
