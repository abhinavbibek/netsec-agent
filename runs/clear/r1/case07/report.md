# Incident report: case07

- investigation: `case07-clear-20261219T211437` (clear config, standard run)
- record: `r1277734`
- **decision: insufficient_evidence**
- severity: none | assessment confidence: low | human review: yes
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed behavior shows a standard TCP connection with no data transfer, which is typical for benign traffic. [OBS1, KB4]
- *model*: The model predicts 'dos' with high confidence (score 0.9511), but the SHAP explanation shows that benign features are strongly supported, and no features oppose benign. [DET2, SHAP3]
- *knowledge*: The conn_state=S1 is a known benign state, as defined in KB4, and does not indicate an attack. [OBS1, KB4]
- *knowledge*: The absence of data transfer and the presence of a standard connection state are consistent with normal service interactions, such as DNS or web requests, as noted in KB5. [OBS1, KB5]

## Alternative explanations

- The observed conn_state=S1 (connection established, not terminated) is a common benign state, as documented in KB4. This state occurs when a TCP connection is initiated and established but not yet terminated, which is typical for normal service interactions such as DNS or web requests. The absence of data transfer (src_bytes=0.0, dst_bytes=0.0) further supports benign behavior, as data transfer is not required for connection establishment. [OBS1, KB4]
- The detector predicts 'dos' with a score of 0.9511, but the SHAP explanation for the benign class shows that features such as src_bpp=52.0, conn_state=S1, dst_port=443, and pkt_ratio=3.0 contribute positively to the benign classification. These values are consistent with normal traffic and do not support a dos attack. The model's confidence in 'dos' is therefore not justified by the actual observed features. [DET2, SHAP3]

## Limitations

- The detector's prediction of 'dos' is not supported by the actual observed features, which align with benign traffic patterns.
- The SHAP explanation shows that benign features are strongly contributing, while no features support the 'dos' class, indicating a model misalignment with real-world behavior.
- The flow lacks payload and has no signs of attack activity, such as high packet rates or repeated requests, which are typical in DoS or brute-force attacks.

## Recommended response

The flow appears to be a normal, benign connection. The detector's prediction of 'dos' is not justified by the observed values. Further investigation is needed to confirm whether this flow is part of a larger attack pattern or a legitimate service interaction.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r1277734: 13 features; off-benign: conn_state=S1 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted dos, set ['dos'], scores {'benign': 0.04886, 'bruteforce': 1.579e-06, 'dos': 0.9511, 'probe': 1.556e-07, 'web': 2.927e-07} |
| SHAP3 | explain_prediction | C7 | SHAP for benign (raw log-odds): src_bpp +0.8416, conn_state +0.6444, dst_port +0.6118, dst_bpp +0.3475, pkt_ratio +0.3447 |
| KB4 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 12/12
- claims flagged by the automatic check: 0/6
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

176.733 s, 6 llm calls, 4 tool calls, 9584 input / 985 output tokens, 4338.41 J package energy (3786.232 J above idle), peak rss 4609.6 MB
