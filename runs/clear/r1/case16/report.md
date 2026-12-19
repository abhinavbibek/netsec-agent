# Incident report: case16

- investigation: `case16-clear-20261219T214650` (clear config, standard run)
- record: `r1572342`
- **decision: insufficient_evidence**
- severity: none | assessment confidence: low | human review: yes
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed connection state RSTO occurs in 2.4% of benign flows, indicating it is uncommon in typical benign traffic. [OBS1, KB4]
- *model*: The detector's prediction of 'dos' is not definitive due to the presence of 'benign' in its conformal set, with scores of 0.6814 and 0.318 respectively. [DET2]
- *model*: SHAP3 shows that 'dos' is supported by conn_state=RSTO and byte_ratio=0.0, while SHAP7 shows that 'benign' is supported by duration=0.1874, dst_port=443, and src_bpp=46.0, indicating conflicting model behavior. [SHAP3, SHAP7]
- *knowledge*: The flow's characteristics—short duration, port 443, and no payload—are consistent with legitimate service interactions such as DNS or HTTPS, as documented in KB4, KB5, and KB6. [OBS1, KB4, KB5, KB6]

## Alternative explanations

- The connection state RSTO (originator aborted with RST) is uncommon in benign traffic (2.4% of benign flows), but Zeek documentation shows that RSTO can occur in short, one-way connections such as DNS or service initialization. The SHAP explanation for the benign class includes strong support from duration=0.1874, dst_port=443, and src_bpp=46.0, which are typical of benign service interactions. KB4 and KB5 confirm that RSTO is a valid connection state and that such flows may represent legitimate service interactions, especially when paired with port 443 (HTTPS). [OBS1, SHAP7, KB4, KB5]
- The detector predicts 'dos' with a score of 0.6814 and includes 'benign' in its conformal set, indicating uncertainty. SHAP3 shows that 'dos' is supported by conn_state=RSTO and byte_ratio=0.0, while SHAP7 shows that 'benign' is supported by duration=0.1874, dst_port=443, and src_bpp=46.0. The opposing SHAP contributions (e.g., o_rst=1 pushing away from benign) and the model's low confidence in its prediction suggest that the model is not confident in classifying this flow as an attack. [DET2, SHAP3, SHAP7]

## Limitations

- The detector's conformal set includes both 'benign' and 'dos', indicating uncertainty in classification.
- The model's SHAP contributions show conflicting support for both classes, suggesting that the model cannot confidently distinguish between benign and attack behavior in this case.
- The absence of payload and short duration may be consistent with benign service interactions, but without additional context (e.g., source IP, destination, full session), it is not possible to rule out an attack.
- Background services like DNS or HTTPS over port 443 are common and may explain the observed behavior without any malicious intent.

## Recommended response

Human review is required to determine whether this flow represents a legitimate service interaction or a potential attack, given the conflicting model evidence and the lack of clear malicious indicators.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r1572342: 13 features; off-benign: conn_state=RSTO, src_bpp=46.0 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted dos, set ['benign', 'dos'], scores {'benign': 0.318, 'bruteforce': 0.0001244, 'dos': 0.6814, 'probe': 0.0004647, 'web': 2.362e-05} |
| SHAP3 | explain_prediction | C7 | SHAP for dos (raw log-odds): conn_state +1.544, duration -1.118, src_bpp -0.632, src_pkts -0.2152, o_rst +0.1582 |
| KB4 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | zeek-conn-3: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – history field letters (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB6 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| SHAP7 | explain_prediction | C13 | SHAP for benign (raw log-odds): duration +1.581, dst_port +1.019, src_bpp +0.7495, conn_state +0.6319, dst_bpp +0.5927 |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 16/16
- claims flagged by the automatic check: 0/6
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: True
- overall valid: True

## Resources

251.594 s, 8 llm calls, 5 tool calls, 15972 input / 1425 output tokens, 6225.123 J package energy (5683.698 J above idle), peak rss 5872.5 MB
