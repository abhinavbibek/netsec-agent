# Incident report: case07

- investigation: `case07-lean-20261219T010421` (lean config, standard run)
- record: `r1277734`
- **decision: insufficient_evidence**
- severity: none | assessment confidence: low | human review: yes
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed connection state is S1, which is a normal established connection as defined in Zeek documentation (KB4). [OBS1, KB4]
- *model*: The model predicts 'dos' with a score of 0.9511, but SHAP3 shows strong positive contributions to the benign class from src_bpp=52.0 and conn_state=S1, indicating a misalignment between model prediction and actual traffic features. [DET2, SHAP3]
- *knowledge*: The attack profile described in KB6 (Slowloris) requires incomplete HTTP requests and multiple connections, which are not reflected in the observed zero byte counts or connection state S1. [DET2, KB6]
- *observed*: The absence of byte counts and the presence of a normal connection state (S1) on port 443 are consistent with benign HTTPS traffic, as documented in KB4 and KB5. [OBS1, KB4, KB5]

## Alternative explanations

- The observed conn_state=S1 and dst_port=443 are consistent with a normal HTTPS connection. Zeek documentation (KB4) confirms that S1 indicates a connection established and not terminated, which is typical for legitimate traffic. KB5 describes DNS over UDP on port 53, but this does not apply here as the destination is 443. The absence of byte counts in the summary (as noted in KB4) is expected for S1 and does not indicate an attack. [OBS1, KB4, KB5]
- The model predicts 'dos' with a score of 0.9511, but SHAP3 shows strong positive contributions to the benign class from src_bpp=52.0 and conn_state=S1, indicating that the model's prediction is not well-supported by actual traffic features. KB6 describes Slowloris as an attack that establishes many connections with incomplete HTTP headers, which would show different patterns—such as high packet counts, non-zero byte flows, and repeated connection attempts—none of which are observed here. [DET2, SHAP3, KB6]

## Limitations

- The model's prediction of 'dos' is not supported by the actual traffic features, as shown by SHAP3 contributions favoring benign.
- The detector's conformal set includes only 'dos', but the observed values (e.g., zero bytes, S1 state) are typical of normal HTTPS traffic, not a DoS attack.
- Background services such as DNS (KB5) or NTP may appear in attack captures, but no such service is indicated here.

## Recommended response

Human review is required to validate whether the flow is part of a larger attack pattern or a legitimate service interaction. The current evidence does not confirm an attack and is inconsistent with known attack behaviors.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r1277734: 13 features; off-benign: none |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted dos, set ['dos'], scores {'benign': 0.04886, 'bruteforce': 1.579e-06, 'dos': 0.9511, 'probe': 1.556e-07, 'web': 2.927e-07} |
| SHAP3 | explain_prediction | C7 | SHAP for benign (raw log-odds): src_bpp +0.8416, conn_state +0.6444, dst_port +0.6118, dst_bpp +0.3475, pkt_ratio +0.3447 |
| KB4 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB6 | search_knowledge | C9 | imperva-slowloris-1: What is Slowloris? \| Examples & Mitigation Techniques (Imperva Learning Center) <https://www.imperva.com/learn/ddos/slowloris/> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 15/15
- claims flagged by the automatic check: 0/6
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

144.763 s, 6 llm calls, 4 tool calls, 9133 input / 1077 output tokens, 3588.93 J package energy (3290.33 J above idle), peak rss 5208.3 MB
