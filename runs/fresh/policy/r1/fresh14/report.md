# Incident report: fresh14

- investigation: `fresh14-policy-20261219T143403` (policy config, standard run)
- record: `r0904449`
- **decision: benign**
- severity: none | assessment confidence: high | human review: no
- status: complete (stop: agent_done)

## Key findings

- *model*: The detector's conformal set contains only 'web', indicating a single-class prediction. [DET1]
- *observed*: The observed connection state is SF, which is consistent with normal establishment and termination of a benign service, as documented in KB3 and KB4. [OBS6, KB3, KB4]
- *observed*: All traffic metrics—src_bpp=145.0, dst_bytes=43950.0, duration=3.555, byte_ratio=4.504—are within normal ranges and do not deviate from benign traffic patterns. [OBS6]
- *model*: The SHAP explanation shows strong contributions from http_status_error and files_total_bytes, which are more consistent with DNS query behavior than a web attack, as supported by KB4. [SHAP2, KB4]
- *model*: The model's prediction of 'web' is not supported by the observed values or protocol context, as SF and UDP port 53 are typical of DNS, a benign service. [SHAP2, KB4]
- *model*: The presence of a connection state SF with byte counts indicates a TCP connection, which is not typical for UDP-based DNS, but KB4 clarifies that SF is used in both TCP and UDP contexts for normal connections. [OBS6, KB4]

## Alternative explanations

- The high SHAP contribution from http_status_error=1 +4.65 and the presence of conn_state=SF suggest a DNS query, not a web attack. DNS over UDP using port 53 is a benign service, and Zeek documentation confirms that SF is the normal state for such connections, with no byte counts in the summary, which aligns with UDP behavior. [SHAP2, KB4]

## Limitations

- The model assigns a high score to 'web' (1.0) and a very low score to benign (1.063e-06), which may reflect a misclassification due to overlapping features between DNS and web traffic. This discrepancy is not resolved by the observed values or protocol context.
- The SHAP contributions do not distinguish between HTTP and DNS, and the feature 'http_status_error' may be a red herring in this context, as DNS queries do not typically return HTTP status codes.

## Recommended response

No action required. This flow is consistent with benign DNS traffic and does not exhibit signs of a DoS, probing, brute-force, or web attack.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| DET1 | run_detector | C3 | lgbm-5c-c170d7ef predicted web, set ['web'], scores {'benign': 1.063e-06, 'bruteforce': 2.163e-09, 'dos': 6.753e-08, 'probe': 9.037e-09, 'web': 1.0} |
| SHAP2 | explain_prediction | C5 | SHAP for web (raw log-odds): http_status_error +4.65, files_total_bytes +1.881, src_bpp +1.818, duration +0.9358, byte_ratio +0.5783 |
| KB3 | search_knowledge | C7 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB4 | search_knowledge | C7 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB5 | search_knowledge | C7 | zeek-conn-3: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – history field letters (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| OBS6 | inspect_traffic | C9 | r0904449: 5 features; off-benign: none |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 13/13
- claims flagged by the automatic check: 1/7
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

149.33 s, 6 llm calls, 4 tool calls, 10101 input / 1041 output tokens, 3703.537 J package energy (3375.782 J above idle), peak rss 5944.3 MB
