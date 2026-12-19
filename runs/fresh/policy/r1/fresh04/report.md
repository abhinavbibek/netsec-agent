# Incident report: fresh04

- investigation: `fresh04-policy-20261219T133257` (policy config, standard run)
- record: `r0033655`
- **decision: insufficient_evidence**
- severity: none | assessment confidence: low | human review: yes
- status: complete (stop: agent_done)

## Key findings

- *model*: The detector predicts a DOS attack with high confidence (score 1.0 vs. benign 1.26e-05), and the conformal set is single-class ['dos']. [DET1]
- *observed*: The observed connection state is RSTO, which is a half-open TCP connection. This is not a typical indicator of a DOS attack, as RSTO is commonly seen in legitimate traffic such as DNS queries or service discovery. [OBS2, KB4, KB5]
- *observed*: The flow shows zero data transfer (src_bytes=0.0, dst_bytes=0.0) and low src_bpp (40.0), which is consistent with a benign DNS query and not with a volumetric or sustained DOS attack. [OBS2, KB6]
- *model*: The model explanation shows a strong positive contribution from src_bpp=40.0 (+2.03) and conn_state=RSTO (+1.584), which are features that may be misaligned with a DOS attack. The absence of data transfer (files_total_bytes=0.0) and low packet counts (src_pkts=6) are not typical of a sustained attack and contradict the model's prediction. [SHAP3]
- *observed*: The observed dst_port=22 is unusual for a DNS query (which uses port 53), and this may indicate a misclassification or a misaligned service detection. However, KB6 notes that DNS over UDP uses port 53, and port 22 is typically used for SSH, which is not a DNS service. [OBS2, KB6]

## Alternative explanations

- The connection state RSTO, combined with zero byte counts and a dst_port of 22, is consistent with a DNS query initiated by a client to a server. KB4 and KB5 describe RSTO as a half-open connection that may occur during legitimate DNS or service discovery traffic. KB6 notes that DNS over UDP uses port 53 and has no TCP state, but the observed flow shows a TCP connection with RSTO, which may be a misclassification or a benign service interaction. The absence of data transfer (src_bytes=0.0, dst_bytes=0.0) and low src_bpp (40.0) aligns with benign DNS queries, which are common and typically short-lived. [OBS2, KB4, KB5, KB6]

## Limitations

- The detector's prediction of 'dos' is based on a single flow with minimal data transfer and a half-open connection, which is not typical of a DOS attack. The model's SHAP contributions highlight features that are more consistent with benign DNS traffic, contradicting the prediction.
- The service field is missing (service=-), and the dst_port=22 is not typical for DNS, which may indicate a misclassification or a lack of service detection in the flow.
- The flow has no data transfer (src_bytes=0.0, dst_bytes=0.0), which is inconsistent with a volumetric DOS attack, and the low src_bpp (40.0) is below the benign median (150.0), suggesting a benign interaction rather than an attack.

## Recommended response

The evidence does not support a DOS attack. The flow appears to be a benign service interaction, possibly a DNS query or a failed SSH connection, with a half-open connection state. The model prediction is likely incorrect due to misalignment with observed values. A human review is required to validate the service and port context and to confirm whether the connection state and data transfer are consistent with a legitimate service or an attack.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| DET1 | run_detector | C3 | lgbm-5c-c170d7ef predicted dos, set ['dos'], scores {'benign': 1.261e-05, 'bruteforce': 1.277e-07, 'dos': 1.0, 'probe': 1.612e-06, 'web': 1.577e-07} |
| OBS2 | inspect_traffic | C7 | r0033655: 13 features; off-benign: dst_port=22, src_bpp=40.0 |
| SHAP3 | explain_prediction | C9 | SHAP for dos (raw log-odds): src_bpp +2.03, conn_state +1.584, files_total_bytes +0.3628, dst_bpp +0.3121, o_rst +0.2032 |
| KB4 | search_knowledge | C11 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C11 | zeek-conn-2: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 2) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB6 | search_knowledge | C11 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 13/13
- claims flagged by the automatic check: 0/6
- failed tool calls kept in trace: 1
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

213.832 s, 7 llm calls, 5 tool calls, 12095 input / 1319 output tokens, 5278.735 J package energy (4628.909 J above idle), peak rss 5318.4 MB
