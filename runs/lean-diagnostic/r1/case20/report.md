# Incident report: case20

- investigation: `case20-lean-20261218T235729` (lean config, diagnostic run)
- record: `r0439613`
- **decision: insufficient_evidence**
- severity: none | assessment confidence: low | human review: yes
- status: incomplete (stop: agent_done)

## Key findings

- *observed*: The flow shows benign characteristics in service and protocol, with proto=udp and service=- (benign share 0.171), and conn_state=SF (benign share 0.844). [OBS1]
- *model*: The model predicts 'dos' with a score of 0.3912, but the conformal set includes 'benign', 'bruteforce', and 'dos', indicating uncertainty and lack of exclusivity. [DET2]
- *model*: The SHAP explanation for the benign class shows strong contributions from conn_state=SF (+0.8315) and dst_port=3478 (+0.6017), indicating that these features are key to the model's benign prediction. [SHAP3]
- *observed*: The observed behavior (short duration, low bytes, single packet) is typical of a benign STUN handshake, not a sustained or volumetric attack. [OBS1]
- *knowledge*: The presence of UDP port 3478 in standard IETF documentation (e.g., STUN) supports the interpretation that this flow is part of normal NAT traversal, not an attack. []

## Alternative explanations

- The observed conn_state=SF and dst_port=3478 are consistent with STUN (Session Traversal Utilities for NAT), a standard UDP service used in peer-to-peer networking. This service is benign and commonly used in 5G edge server environments for NAT traversal. The SHAP contributions for conn_state=SF and dst_port=3478 strongly support the benign classification, indicating that the flow is not anomalous in behavior. [OBS1, SHAP3]

## Limitations

- The search_knowledge tool is unavailable, preventing verification of the specific service at port 3478 in the context of 5G O-RAN edge servers.
- The detector's conformal set includes 'benign', which means the model cannot rule out benign activity, and the SHAP values favor benign, yet the prediction is not confident.
- A single flow with low volume and short duration cannot be definitively linked to an attack without additional context or correlation with other flows.
- required evidence missing from: search_knowledge

## Recommended response

Human review is required to confirm whether the flow is part of a legitimate service or an undetected attack vector, especially given the absence of supporting evidence from knowledge sources and the conflicting model output.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r0439613: 13 features; off-benign: none |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted dos, set ['benign', 'bruteforce', 'dos'], scores {'benign': 0.269, 'bruteforce': 0.2183, 'dos': 0.3912, 'probe': 0.06289, 'web': 0.05861} |
| SHAP3 | explain_prediction | C7 | SHAP for benign (raw log-odds): conn_state +0.8315, dst_port +0.6017, dst_bpp +0.5236, http_status_error +0.4392, duration +0.4169 |

## Validation

- hash chain intact: True
- required tools completed: False (missing ['search_knowledge'])
- cited evidence ids resolving: 6/6
- claims flagged by the automatic check: 1/6
- failed tool calls kept in trace: 2
- follow-up on ambiguous conformal set: True
- overall valid: False

## Resources

138.392 s, 7 llm calls, 5 tool calls, 10433 input / 1067 output tokens, 3432.148 J package energy (2767.938 J above idle), peak rss 7121.6 MB
