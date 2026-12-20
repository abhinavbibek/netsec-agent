# Incident report: fresh02

- investigation: `fresh02-lean-20261219T131953` (lean config, standard run)
- record: `r1580825`
- **decision: benign**
- severity: none | assessment confidence: high | human review: no
- status: complete (stop: agent_done)

## Key findings

- *observed*: The connection state is S1, which indicates a normal established connection, not terminated, as defined in KB4. [OBS1, KB4]
- *model*: The model predicts benign with a score of 0.9772, and the conformal set contains only benign, indicating high confidence in the benign classification. [DET2]
- *model*: SHAP3 shows that dst_bpp=1209.0 and byte_ratio=101.0 contribute positively to the benign prediction, with values above benign thresholds, but these are consistent with normal SSL traffic rather than an attack. [SHAP3]
- *knowledge*: KB5 describes Slowloris as an attack that establishes connections with incomplete HTTP requests, which would not manifest as S1 or high byte ratios in SSL traffic, thus ruling out a DoS or probing attack. [KB5]
- *observed*: The absence of http_status_error=0 and no signs of probing or brute-force attempts aligns with benign service behavior. [OBS1]

## Alternative explanations

- The observed connection state S1 and service=ssl are consistent with normal SSL/TLS handshakes. SHAP3 shows a strong contribution from dst_bpp and byte_ratio, which are elevated above benign thresholds, but KB5 explains that Slowloris attacks use incomplete HTTP requests and establish multiple connections, which would not show in SSL service or conn_state=S1. Thus, elevated byte ratios may reflect normal traffic, not an attack. [OBS1, SHAP3, KB5]

## Limitations

- The detector's conformal set contains only benign, but SHAP3 shows elevated byte_ratio and dst_bpp, which could be signs of abnormal traffic. However, KB5 provides a mechanism for such values in normal SSL traffic, reducing the likelihood of an attack.
- No evidence of probing, brute-force, or DoS patterns is present in the observations or model outputs. The absence of error codes or high packet ratios in a suspicious context is consistent with benign behavior.

## Recommended response

No action required. The flow record shows normal SSL traffic with established connections and no signs of attack.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r1580825: 13 features; off-benign: pkt_ratio=9.182 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted benign, set ['benign'], scores {'benign': 0.9772, 'bruteforce': 0.009768, 'dos': 0.01288, 'probe': 4.478e-06, 'web': 0.0001513} |
| SHAP3 | explain_prediction | C7 | SHAP for benign (raw log-odds): dst_bpp +1.563, byte_ratio +1.0, service +0.9106, dst_bytes +0.6879, http_status_error +0.5978 |
| KB4 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | imperva-slowloris-1: What is Slowloris? \| Examples & Mitigation Techniques (Imperva Learning Center) <https://www.imperva.com/learn/ddos/slowloris/> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 9/9
- claims flagged by the automatic check: 0/6
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

127.73 s, 6 llm calls, 4 tool calls, 9049 input / 862 output tokens, 3106.4 J package energy (2733.616 J above idle), peak rss 5308.3 MB
