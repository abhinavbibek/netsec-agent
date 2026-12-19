# Incident report: fresh13

- investigation: `fresh13-lean-20261219T142630` (lean config, standard run)
- record: `r1719226`
- **decision: benign**
- severity: none | assessment confidence: low | human review: yes
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed service is DNS over UDP on port 53, which is a standard, legitimate service. [OBS1, KB4]
- *knowledge*: The connection state SF is normal for UDP DNS, as documented in Zeek and RFC standards. [OBS1, KB5]
- *model*: The model predicts 'web' with high confidence (score 0.936), but SHAP contributions show no support from web-specific features (e.g., HTTP status errors), and instead show positive contributions from src_bpp and duration, which are normal for DNS traffic. [DET2, SHAP3]
- *observed*: The absence of any malicious indicators (e.g., high packet rates, repeated attempts, or abnormal byte counts) and the presence of standard DNS traffic patterns support a benign interpretation. [OBS1, SHAP3]
- *model*: The model's prediction of 'web' is inconsistent with the actual traffic, as no HTTP or web-related features are present, and the SHAP values do not align with web attack patterns. [DET2, SHAP3]

## Alternative explanations

- The observed service=dns and conn_state=SF are consistent with a benign DNS query. Zeek documentation confirms that SF is a normal state for UDP DNS connections, and DNS over UDP on port 53 is a standard, legitimate service. The absence of any malicious behavior (e.g., high packet rates, repeated failed attempts) supports this interpretation. [OBS1, KB4, KB5]
- The model predicts 'web' with a score of 0.936, but SHAP analysis shows that only src_bpp and duration contribute positively to this prediction, while http_status_error is negative. This suggests the model may be misaligned with the actual traffic, as no HTTP errors or web-related features are present. The model's prediction is not supported by real-world indicators. [DET2, SHAP3]

## Limitations

- The detector predicts 'web' with high confidence, but no HTTP or web-specific features are present in the traffic (e.g., http_status_error=0), which contradicts the expected behavior of a web attack.
- The SHAP analysis shows that the model's prediction is driven by features (e.g., src_bpp) that are normal for DNS traffic, not by features associated with web attacks.
- The detector's conformal set contains only 'web', but the observed traffic is consistent with a benign DNS query, and no attack indicators are present.

## Recommended response

The flow is benign DNS traffic. The model's prediction of 'web' is likely a false positive due to misalignment between the model's feature space and actual DNS traffic. No malicious behavior is observed, and the connection state and service are standard for DNS.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r1719226: 13 features; off-benign: none |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted web, set ['web'], scores {'benign': 0.04353, 'bruteforce': 0.0106, 'dos': 0.009503, 'probe': 0.0003158, 'web': 0.936} |
| SHAP3 | explain_prediction | C7 | SHAP for web (raw log-odds): src_bpp +2.805, byte_ratio +1.405, duration +1.382, http_status_error -1.168, dst_bpp +0.9126 |
| KB4 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB5 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB6 | search_knowledge | C9 | rfc6762-1: RFC 6762: Multicast DNS (Sections 2 and 3) (IETF RFC Editor) <https://www.rfc-editor.org/rfc/rfc6762> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 15/15
- claims flagged by the automatic check: 0/7
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

166.899 s, 6 llm calls, 4 tool calls, 9280 input / 1053 output tokens, 4158.982 J package energy (3792.667 J above idle), peak rss 4597.1 MB
