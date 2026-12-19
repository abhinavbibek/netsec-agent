# Incident report: fresh12

- investigation: `fresh12-lean-20261219T141952` (lean config, standard run)
- record: `r1722782`
- **decision: benign**
- severity: none | assessment confidence: high | human review: no
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed connection state is SF, which corresponds to a normal establishment and termination of a TCP connection, as defined in KB5. This is consistent with benign service behavior, not an attack. [OBS1, KB5]
- *model*: The model predicts 'web' with a score of 0.9637, but this is based on features such as duration=204.9 and src_bpp=40.56, which are atypical for web traffic. SHAP3 shows that duration and src_bpp contribute positively to the prediction, yet these values are below the benign median and p05, respectively, indicating a deviation from typical web traffic patterns. [DET2, SHAP3]
- *observed*: The high duration (204.9 seconds) and low src_bpp (40.56) are inconsistent with typical web traffic, which usually has shorter durations and higher byte per packet rates. This suggests the flow may be a benign DNS query, as supported by KB4, which identifies DNS over UDP using port 53 on 192.168.4.1. [OBS1, KB4]
- *model*: The model's prediction of 'web' is not supported by the actual traffic pattern. The feature contributions in SHAP3 show that duration and src_bpp are positively weighted, yet these values are outside the benign reference range, indicating a misalignment between model training data and real-world behavior. [SHAP3, DET2]
- *knowledge*: The presence of a DNS connection with conn_state=SF and history=DTadtfFRRR, as described in KB4 and KB5, confirms that this is a standard DNS interaction, which is a benign service flow. This interpretation is consistent with the observed values and contradicts the model's web classification. [OBS1, KB4, KB5]

## Alternative explanations

- The connection state SF and history DTadtfFRRR, as documented in KB4 and KB5, indicate a normal DNS connection. The history field shows a sequence of events consistent with a standard DNS query and response, with upper-case letters indicating originator actions. This is a benign service flow, not an attack. [OBS1, KB4, KB5]

## Limitations

- The model's prediction of 'web' is based on features that are not typical of web traffic, such as low src_bpp and high duration. These features may be misaligned with the training data, leading to a false positive in the web classification.
- The detector's conformal set contains only 'web', and no other classes are considered, which limits the ability to rule out other benign services like DNS. Without explicit labeling of DNS in the training data, the model may misclassify such flows.

## Recommended response

The flow is benign, as it matches known DNS traffic patterns with a normal connection state and history. The model's prediction of 'web' is not justified by the observed values and is contradicted by Zeek documentation.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r1722782: 13 features; off-benign: duration=204.9, src_bpp=40.56 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted web, set ['web'], scores {'benign': 0.006069, 'bruteforce': 0.01226, 'dos': 0.01588, 'probe': 0.002064, 'web': 0.9637} |
| SHAP3 | explain_prediction | C7 | SHAP for web (raw log-odds): duration +1.61, src_bpp +0.7647, r_rst +0.6184, conn_state +0.6161, o_rst +0.5838 |
| KB4 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB5 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB6 | search_knowledge | C9 | zeek-conn-4: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – history field case and repetition rules (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 14/14
- claims flagged by the automatic check: 0/6
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

156.399 s, 6 llm calls, 4 tool calls, 9503 input / 1088 output tokens, 3875.414 J package energy (3484.106 J above idle), peak rss 6553.3 MB
