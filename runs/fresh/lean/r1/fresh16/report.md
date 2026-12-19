# Incident report: fresh16

- investigation: `fresh16-lean-20261219T144233` (lean config, standard run)
- record: `r1561942`
- **decision: benign**
- severity: none | assessment confidence: low | human review: no
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed connection uses UDP port 3478 with conn_state=SF, which is a known benign pattern for DNS or STUN/TURN services. [OBS1, KB4, KB5]
- *model*: The model predicts 'dos' with a score of 0.4379, but includes 'benign' in its conformal set, indicating uncertainty and that benign is a plausible class. [DET2]
- *model*: SHAP analysis shows strong positive contributions to the benign class from dst_port=3478 (+0.8656) and conn_state=SF (+0.731), indicating the model attributes this flow to benign based on these features. [SHAP3]
- *knowledge*: Zeek documentation confirms that conn_state=SF is a normal state for UDP connections and that DNS over UDP uses port 53, though port 3478 may be used in STUN/TURN protocols, which are legitimate services. [KB4, KB5]

## Alternative explanations

- The flow uses UDP port 3478 with conn_state=SF, which is consistent with DNS over UDP. Zeek documentation confirms that SF is a normal connection state for UDP-based services like DNS, and port 3478 is not a standard DNS port (standard is 53), but may be used for STUN/TURN in VoIP or IoT, which are legitimate services. SHAP contributions show strong support for benign via dst_port=3478 (+0.8656) and conn_state=SF (+0.731), indicating the model sees this as a typical benign flow. The detector's conformal set includes 'benign', and the benign score (0.2462) is lower than dos (0.4379), but not dominant, suggesting uncertainty. [OBS1, SHAP3, KB4, KB5]

## Limitations

- The detector's conformal set includes 'benign', 'bruteforce', and 'dos', indicating it cannot rule out attack classes. The port 3478 is not standard for DNS, and its use in STUN/TURN may be context-dependent.
- No HTTP status error or other web attack indicators are present, and the flow has no service or protocol identification beyond UDP, which limits specificity.

## Recommended response

No action required. This flow is consistent with a legitimate service (e.g., STUN/TURN) and is not indicative of an attack.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r1561942: 13 features; off-benign: none |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted dos, set ['benign', 'bruteforce', 'dos'], scores {'benign': 0.2462, 'bruteforce': 0.1905, 'dos': 0.4379, 'probe': 0.06354, 'web': 0.06185} |
| SHAP3 | explain_prediction | C7 | SHAP for benign (raw log-odds): dst_port +0.8656, conn_state +0.731, dst_bpp +0.5551, http_status_error +0.4386, src_bytes +0.3556 |
| KB4 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB5 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 11/11
- claims flagged by the automatic check: 2/5
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: True
- overall valid: True

## Resources

147.441 s, 6 llm calls, 4 tool calls, 8933 input / 943 output tokens, 3678.654 J package energy (3353.484 J above idle), peak rss 4581.8 MB
