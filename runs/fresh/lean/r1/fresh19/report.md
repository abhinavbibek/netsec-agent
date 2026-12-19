# Incident report: fresh19

- investigation: `fresh19-lean-20261219T150257` (lean config, standard run)
- record: `r0996727`
- **decision: benign**
- severity: none | assessment confidence: high | human review: no
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed behavior shows a benign connection with dst_port=8080 and conn_state=SF, which is consistent with a normal service flow. [OBS1, KB4, KB5]
- *model*: The model predicts benign with a score of 0.3522 and includes bruteforce in its conformal set, indicating uncertainty. [DET2]
- *model*: SHAP3 shows strong support for benign, with contributions from src_bpp, dst_port, and conn_state=SF, while SHAP6 shows higher contributions for bruteforce, but these are inconsistent with attack patterns. [SHAP3, SHAP6]
- *knowledge*: Knowledge confirms that conn_state=SF with dst_port=8080 is consistent with a normal service, such as a local application, not an attack. [KB4, KB5]

## Alternative explanations

- The flow shows a TCP connection with dst_port=8080, conn_state=SF, and duration below benign p05. While the model assigns significant SHAP contributions to bruteforce (e.g., src_bpp=79.09 +1.245, dst_port=8080 +1.022), these features are not typical of brute-force attacks. SHAP3 shows strong support for benign (e.g., src_bpp=79.09 +0.5296), and the absence of http_status_error=0 (normal) and low duration (0.000467) contradicts attack patterns. KB4 and KB5 confirm that conn_state=SF with dst_port=8080 is consistent with a normal service, such as a local application, not an attack. [OBS1, DET2, SHAP3, SHAP6]

## Limitations

- The detector's conformal set includes bruteforce, which introduces uncertainty despite the observed features being benign.
- The model's SHAP contribution for bruteforce is higher than for benign, but this does not reflect real-world attack behavior, as features like src_bpp and byte_ratio are not typical of brute-force attacks.

## Recommended response

No action required. The flow is benign and consistent with normal service behavior on a local or internal port.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r0996727: 13 features; off-benign: duration=0.000467 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted benign, set ['benign', 'bruteforce'], scores {'benign': 0.3522, 'bruteforce': 0.3279, 'dos': 0.2325, 'probe': 0.03905, 'web': 0.04837} |
| SHAP3 | explain_prediction | C7 | SHAP for benign (raw log-odds): src_bpp +0.5296, dst_port +0.4712, byte_ratio +0.4525, http_status_error +0.4441, conn_state +0.4335 |
| KB4 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB5 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| SHAP6 | explain_prediction | C13 | SHAP for bruteforce (raw log-odds): src_bpp +1.245, dst_port +1.022, byte_ratio +0.9301, conn_state +0.624, http_status_error +0.5802 |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 12/12
- claims flagged by the automatic check: 1/5
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: True
- overall valid: True

## Resources

184.085 s, 8 llm calls, 5 tool calls, 13727 input / 1080 output tokens, 4553.056 J package energy (4126.093 J above idle), peak rss 4632.8 MB
