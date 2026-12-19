# Incident report: fresh23

- investigation: `fresh23-lean-20261219T152741` (lean config, standard run)
- record: `r0432324`
- **decision: insufficient_evidence**
- severity: none | assessment confidence: low | human review: yes
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed service=dns and dst_port=5353 indicate a DNS-like query, consistent with mDNS as defined in KB5 and supported by KB6. [OBS1, KB4, KB5, KB6]
- *model*: The detector's prediction of bruteforce is not well-supported by the data, as SHAP3 shows strong positive contributions from service=dns and src_bpp, which are typical of benign DNS/mDNS traffic. [DET2, SHAP3]
- *model*: The benign class in the detector's conformal set is well-supported by SHAP7, which shows strong positive contributions from service=dns and src_bpp, indicating that the model sees this flow as consistent with benign behavior. [DET2, SHAP7]
- *observed*: The duration of 0.000401 seconds is below the benign median (16.52), and src_bpp=447.0 is above the benign p95 (median 150.0), but these are typical for short UDP queries and variable packet sizes in DNS/mDNS traffic. [OBS1]

## Alternative explanations

- The observed service=dns and dst_port=5353 align with Multicast DNS (mDNS) as defined in RFC 6762 and supported by Zeek documentation. conn_state=S0 indicates a connection attempt with no reply, which is typical for UDP-based queries. This behavior is consistent with legitimate mDNS traffic used by local devices (e.g., IoT devices) to resolve names ending in .local. The duration of 0.000401 seconds is below the benign median (16.52), but this is typical for short UDP queries. src_bpp=447.0 is above the benign p95 (median 150.0), but this is not unusual for DNS/mDNS traffic due to variable packet sizes. These features support a benign interpretation. [OBS1, KB4, KB5, KB6]
- The detector predicts 'bruteforce' with a score of 0.4002 and includes 'benign' in its conformal set, indicating uncertainty. SHAP3 shows strong positive contributions from src_bpp=447.0 (+1.809), service=dns (+1.23), and dst_port=5353 (+0.6286), which are not typical of brute-force attacks. SHAP7 shows a strong positive contribution from service=dns (+1.722) and src_bpp=447.0 (+0.9646) for the benign class, indicating that the model sees these features as consistent with benign behavior. The absence of any negative features (e.g., r_rst=0, dst_bpp=0.0) in the benign explanation further supports that this is not an attack. The model's prediction of bruteforce is not well-supported by the actual data. [DET2, SHAP3, SHAP7]

## Limitations

- The detector's conformal set includes both 'benign' and 'bruteforce', indicating uncertainty. The model does not rule out benign activity, and the observed features (e.g., service=dns, dst_port=5353) are consistent with known benign services.
- The SHAP analysis shows that the features contributing to the 'bruteforce' class (e.g., src_bpp, service=dns) are also strong contributors to the 'benign' class, suggesting that the model is not distinguishing between benign and attack traffic in this case.
- Background services such as DNS and mDNS are common and benign; without additional evidence (e.g., repeated flows, high volume, or connection patterns), it is not possible to confirm an attack.

## Recommended response

No action is required. This flow is consistent with benign mDNS activity. The detector's prediction of bruteforce is likely a false positive due to the model's inability to distinguish between benign DNS/mDNS queries and attack patterns. Further monitoring of similar flows is recommended to validate the model's performance in detecting actual attacks.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r0432324: 13 features; off-benign: duration=0.000401, src_bpp=447.0 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted bruteforce, set ['benign', 'bruteforce'], scores {'benign': 0.184, 'bruteforce': 0.4002, 'dos': 0.1688, 'probe': 0.2407, 'web': 0.006287} |
| SHAP3 | explain_prediction | C7 | SHAP for bruteforce (raw log-odds): src_bpp +1.809, service +1.23, src_bytes +0.6936, duration +0.6347, dst_port +0.6286 |
| KB4 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | rfc6762-1: RFC 6762: Multicast DNS (Sections 2 and 3) (IETF RFC Editor) <https://www.rfc-editor.org/rfc/rfc6762> |
| KB6 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| SHAP7 | explain_prediction | C13 | SHAP for benign (raw log-odds): service +1.722, src_bpp +0.9646, dst_port +0.6639, src_pkts +0.2654, r_rst +0.2618 |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 16/16
- claims flagged by the automatic check: 0/6
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: True
- overall valid: True

## Resources

263.892 s, 8 llm calls, 5 tool calls, 14887 input / 1677 output tokens, 6533.269 J package energy (5958.634 J above idle), peak rss 5827.0 MB
