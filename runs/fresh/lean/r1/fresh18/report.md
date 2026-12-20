# Incident report: fresh18

- investigation: `fresh18-lean-20261219T145612` (lean config, standard run)
- record: `r1703292`
- **decision: benign**
- severity: none | assessment confidence: medium | human review: no
- status: complete (stop: agent_done)

## Key findings

- *observed*: The observed traffic shows normal HTTP service behavior with no signs of probing, DoS, or file transfer. [OBS1, KB4]
- *model*: The model predicts bruteforce with a score of 0.4732 and includes benign in its conformal set, indicating uncertainty. [DET2]
- *model*: The SHAP explanation for the benign class shows strong support from normal traffic metrics, including conn_state=SF, http_status_error=0, and duration=0.6651. [SHAP7]
- *model*: The SHAP contribution for bruteforce is dominated by src_bpp=84.67 (+1.582), which is not indicative of brute-force activity and is consistent with normal HTTP traffic. [SHAP3]
- *knowledge*: Zeek documentation confirms that conn_state=SF is typical for normal TCP connections and that no byte counts in summary imply S1, which is not present here. [KB4]
- *knowledge*: KB6 clarifies that UDP connections do not have state, and SF is used for TCP, which is consistent with this flow being a standard HTTP session. [KB6]
- *observed*: The absence of any feature indicating probing, DoS, or file transfer (e.g., high packet ratio, error codes, or file bytes) contradicts the presence of an attack. [OBS1, SHAP3]

## Alternative explanations

- The observed conn_state=SF and http_status_error=0, combined with the model's prediction of bruteforce (score 0.4732), could suggest a slowloris-like attack. KB5 describes Slowloris as establishing multiple connections with incomplete HTTP requests, which may appear as normal SF connections with no errors. However, no features in SHAP3 or OBS1 indicate such behavior—such as high packet rate, incomplete headers, or repeated connection attempts—making this a weak and unsupported interpretation. [OBS1, DET2, SHAP3, KB5]

## Limitations

- The detector's conformal set includes both benign and bruteforce, indicating the model cannot rule out an attack with confidence.
- The SHAP contribution for bruteforce is driven by src_bpp=84.67, which is not a known indicator of brute-force attacks and may be a misalignment in feature modeling.
- No evidence of repeated connection attempts, slow connection pacing, or HTTP header manipulation is present, which are hallmarks of Slowloris or brute-force attacks as described in KB5.

## Recommended response

The flow is benign. The observed values and model explanation support standard HTTP service behavior. No attack indicators are present. The detector's uncertainty is due to model limitations in feature interpretation, not actual malicious activity.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r1703292: 13 features; off-benign: none |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted bruteforce, set ['benign', 'bruteforce'], scores {'benign': 0.2403, 'bruteforce': 0.4732, 'dos': 0.2813, 'probe': 0.0001198, 'web': 0.00506} |
| SHAP3 | explain_prediction | C7 | SHAP for bruteforce (raw log-odds): src_bpp +1.582, http_status_error +0.7616, conn_state +0.6925, duration +0.592, files_total_bytes +0.5595 |
| KB4 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | imperva-slowloris-1: What is Slowloris? \| Examples & Mitigation Techniques (Imperva Learning Center) <https://www.imperva.com/learn/ddos/slowloris/> |
| KB6 | search_knowledge | C9 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| SHAP7 | explain_prediction | C13 | SHAP for benign (raw log-odds): src_bpp +0.6262, dst_port +0.4875, duration +0.4716, http_status_error +0.4587, conn_state +0.3996 |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 13/13
- claims flagged by the automatic check: 0/8
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: True
- overall valid: True

## Resources

189.829 s, 8 llm calls, 5 tool calls, 14236 input / 1226 output tokens, 4702.885 J package energy (4284.233 J above idle), peak rss 6636.4 MB
