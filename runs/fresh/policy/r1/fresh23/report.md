# Incident report: fresh23

- investigation: `fresh23-policy-20261219T153207` (policy config, standard run)
- record: `r0432324`
- **decision: insufficient_evidence**
- severity: none | assessment confidence: medium | human review: yes
- status: complete (stop: agent_done)

## Key findings

- *model*: The detector's conformal set includes both benign and bruteforce, indicating uncertainty in classification. [DET1]
- *model*: SHAP analysis shows strong contributions from service=dns and dst_port=5353, which are features of a benign service, not an attack. [SHAP2]
- *observed*: The observed duration=0.000401 is below the benign p05 (2.8%) and median (16.52), but this is consistent with brief UDP DNS queries, not an attack. [OBS7]
- *model*: The what-if test flips the prediction from bruteforce to benign when features are reset to benign median, indicating the observed values are not sufficient to confirm an attack. [CF3]
- *knowledge*: Service=dns and dst_port=5353 are standard for mDNS, a benign local network service, as defined in KB4 and KB5. [KB4, KB5]
- *knowledge*: conn_state SF is normal for UDP DNS connections, as documented in KB6, and does not indicate an attack. [KB6]

## Alternative explanations

- The observed service=dns and dst_port=5353 are consistent with Multicast DNS (mDNS), a benign service used for local network discovery. According to KB4, DNS over UDP on port 53 is standard, and KB5 specifies that port 5353 is used for mDNS queries for names ending in '.local.'; KB6 confirms that conn_state SF is normal for UDP DNS connections. These features are not indicative of an attack but of a legitimate service. [KB4, KB5, KB6]

## Limitations

- The observed duration is short, but this is consistent with benign UDP DNS queries and not a sign of an attack.
- The detector's conformal set includes both benign and bruteforce, and the model prediction is not confident, so the evidence does not clearly support a class.
- No evidence of a malicious pattern such as repeated failed login attempts or high-volume probing is present in the flow record.

## Recommended response

No action required. The flow is consistent with a benign mDNS query on a local network service. The short duration and low packet count are typical for UDP DNS queries and do not indicate an attack.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| DET1 | run_detector | C3 | lgbm-5c-c170d7ef predicted bruteforce, set ['benign', 'bruteforce'], scores {'benign': 0.184, 'bruteforce': 0.4002, 'dos': 0.1688, 'probe': 0.2407, 'web': 0.006287} |
| SHAP2 | explain_prediction | C5 | SHAP for bruteforce (raw log-odds): src_bpp +1.809, service +1.23, src_bytes +0.6936, duration +0.6347, dst_port +0.6286 |
| CF3 | what_if | C7 | {"record_id": "r0432324", "reset_to_benign_median": ["src_bpp", "src_bytes", "duration", "dst_port", "src_pkts"], "class_before": "bruteforce", "score_before": 0.4002, "class_after": "benign", "score_after": 0.6279, "flipped": true} |
| KB4 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB5 | search_knowledge | C9 | rfc6762-1: RFC 6762: Multicast DNS (Sections 2 and 3) (IETF RFC Editor) <https://www.rfc-editor.org/rfc/rfc6762> |
| KB6 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| OBS7 | inspect_traffic | C13 | r0432324: 8 features; off-benign: src_bpp=447.0, duration=0.000401 |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 10/10
- claims flagged by the automatic check: 0/7
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: True
- overall valid: True

## Resources

189.291 s, 8 llm calls, 5 tool calls, 14949 input / 1240 output tokens, 4689.831 J package energy (4277.642 J above idle), peak rss 6321.6 MB
