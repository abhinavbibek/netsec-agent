# Incident report: case14

- investigation: `case14-clear-20261219T214114` (clear config, standard run)
- record: `r0904749`
- **decision: attack**, suspected class **web**
- severity: medium | assessment confidence: medium | human review: no
- status: complete (stop: agent_done)

## Key findings

- *observed*: The flow exhibits HTTP status error=1, which is above the benign 95th percentile (median 0.0, pct 100.0), indicating abnormal server response behavior. [OBS1, SHAP3]
- *model*: The model predicts 'web' with a score of 1.0, significantly ahead of benign (2.309e-05) and dos (3.378e-06), and the conformal set contains only 'web'. [DET2]
- *model*: The SHAP explanation shows that http_status_error=1 contributes +5.136 log-odds to the web prediction, indicating it is a key driver of the model's decision. [SHAP3]
- *knowledge*: Zeek's conn_state=SF indicates normal TCP connection establishment and termination, consistent with benign traffic, but does not rule out web attacks such as Slowloris, which may use incomplete HTTP requests to exhaust server resources. [OBS1, KB4, KB6]
- *knowledge*: KB6 describes Slowloris as an attack that establishes multiple connections and sends incomplete HTTP headers, which could result in HTTP status errors and high file byte counts, aligning with the observed features. [KB6]

## Alternative explanations

- The observed conn_state=SF and service=http are typical of benign web traffic, such as DNS or standard HTTP services. KB4 confirms that SF indicates normal establishment and termination, and KB5 notes that UDP connections with SF are common in DNS, suggesting this flow could be a benign service interaction. The presence of http_status_error=1 is anomalous, but may not be directly tied to an attack if it arises from normal server behavior or a misconfigured service. [OBS1, KB4, KB5]

## Limitations

- The flow is a single record (one TCP connection), and web attacks are often distributed across multiple flows. A single flow with an HTTP error may not be sufficient to confirm an attack without additional context.
- The model's prediction of 'web' is based on feature contributions, but SHAP values do not confirm real-world causality; the HTTP status error could be due to a benign service error or misconfiguration.
- KB5 notes that UDP connections with SF are common in DNS, but this flow is TCP and uses port 80, which is not DNS, so the benign DNS interpretation does not apply here.

## Recommended response

Monitor for additional flows with similar HTTP status errors and high file byte counts. Investigate whether the server is under a Slowloris-style attack by checking for multiple connections and incomplete HTTP headers in other flows.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r0904749: 13 features; off-benign: http_status_error=1 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted web, set ['web'], scores {'benign': 2.309e-05, 'bruteforce': 2.408e-07, 'dos': 3.378e-06, 'probe': 5.592e-08, 'web': 1.0} |
| SHAP3 | explain_prediction | C7 | SHAP for web (raw log-odds): http_status_error +5.136, files_total_bytes +2.265, src_bpp +0.7539, duration +0.565, conn_state +0.4737 |
| KB4 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB6 | search_knowledge | C9 | imperva-slowloris-1: What is Slowloris? \| Examples & Mitigation Techniques (Imperva Learning Center) <https://www.imperva.com/learn/ddos/slowloris/> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 11/11
- claims flagged by the automatic check: 0/6
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

155.886 s, 6 llm calls, 4 tool calls, 10218 input / 992 output tokens, 3865.701 J package energy (3530.238 J above idle), peak rss 5011.9 MB
