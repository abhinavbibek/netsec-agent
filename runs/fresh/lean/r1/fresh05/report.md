# Incident report: fresh05

- investigation: `fresh05-lean-20261219T133633` (lean config, standard run)
- record: `r1543228`
- **decision: attack**, suspected class **dos**
- severity: medium | assessment confidence: medium | human review: no
- status: complete (stop: agent_done)

## Key findings

- *observed*: The flow shows a connection attempt with no reply (conn_state=S0) and zero data transfer (src_bytes=0, dst_bytes=0), which is anomalous and consistent with a DoS attack. [OBS1]
- *model*: The model predicts 'dos' with a score of 1.0 and benign with 8.664e-07, indicating a strong classification toward a DoS attack. [DET2]
- *model*: SHAP3 shows that src_bpp=28.0 contributes -1.357 to the benign score, indicating it is a strong feature against benign, and thus supports the attack classification. [SHAP3]
- *knowledge*: KB4 explains that conn_state=S0 means a connection attempt with no reply, which is consistent with a DoS attack such as Slowloris, where incomplete HTTP requests are sent to exhaust server resources. [KB4]
- *knowledge*: KB5 describes Slowloris as an attack that establishes multiple connections with incomplete HTTP headers, which matches the observed behavior of S0 and zero data transfer. [KB5]

## Alternative explanations

- The observed conn_state=S0 (OBS1) indicates a connection attempt with no reply, and src_bpp=28.0 is below the benign median (pct 0.7), which is anomalous. SHAP3 shows src_bpp contributes -1.357 to the benign score, indicating it is a strong feature against benign. KB4 explains that S0 is a connection attempt with no reply, which is consistent with a DoS attack like Slowloris, but could also be a benign service initialization or a failed connection. This suggests the benign alternative is not fully ruled out. [OBS1, SHAP3, KB4]

## Limitations

- The benign alternative is not fully ruled out by the model, as SHAP3 shows src_bpp is below benign median and contributes negatively to benign, but the connection state S0 could also be a benign service initialization or a failed connection.
- The detector's conformal set is ['dos'], but no other attack class (e.g., probe, bruteforce, web) is significantly scored, and the attack is inferred only through connection state and flow behavior, not through specific payload or service-level indicators.

## Recommended response

The flow exhibits characteristics of a DoS attack, specifically a Slowloris-style attack, based on connection state and flow behavior. The attack is likely due to the establishment of incomplete connections (S0) with no data transfer, as supported by KB4 and KB5. However, the evidence is limited to one flow and lacks payload or service-specific indicators, so further analysis of multiple flows or deeper inspection of HTTP headers is recommended.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r1543228: 13 features; off-benign: src_bpp=28.0 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted dos, set ['dos'], scores {'benign': 8.664e-07, 'bruteforce': 6.943e-08, 'dos': 1.0, 'probe': 1.004e-06, 'web': 2.632e-08} |
| SHAP3 | explain_prediction | C7 | SHAP for benign (raw log-odds): src_bpp -1.357, dst_bpp -0.2641, conn_state -0.2233, r_rst +0.1843, http_trans_depth -0.1834 |
| KB4 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | imperva-slowloris-1: What is Slowloris? \| Examples & Mitigation Techniques (Imperva Learning Center) <https://www.imperva.com/learn/ddos/slowloris/> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 8/8
- claims flagged by the automatic check: 0/6
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

136.546 s, 6 llm calls, 4 tool calls, 8955 input / 1024 output tokens, 3381.084 J package energy (2966.127 J above idle), peak rss 5738.2 MB
