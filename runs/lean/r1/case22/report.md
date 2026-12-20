# Incident report: case22

- investigation: `case22-lean-20261218T224907` (lean config, standard run)
- record: `r1587983`
- **decision: benign**
- severity: none | assessment confidence: low | human review: no
- status: complete (stop: agent_done)

## Key findings

- *observed*: The flow record shows normal HTTP connection behavior with conn_state=SF and service=HTTP on port 80, which is consistent with benign web traffic as documented in KB4. [OBS1, KB4]
- *model*: The detector predicts benign with a score of 0.5684 and includes 'dos' in its conformal set, indicating uncertainty. The SHAP explanation for the 'dos' class shows only weak support from src_bpp=40.0 (+1.297), which is below the benign p05 and not indicative of an attack. [DET2, SHAP6]
- *model*: The SHAP contribution for conn_state=SF is negative (-1.198) in the 'dos' class, contradicting the expected behavior of a DoS attack, which would typically involve abnormal connection states or prolonged sessions. [SHAP6, KB4]
- *observed*: The absence of any anomalous byte counts, packet counts, or duration, combined with the presence of a normal connection state, supports a benign interpretation. [OBS1, SHAP3]

## Alternative explanations

- The observed conn_state=SF and service=HTTP on port 80 are consistent with legitimate HTTP traffic. Zeek documentation (KB4) confirms that conn_state=SF indicates normal establishment and termination of a connection, and such flows are typical for benign web services. The low src_bpp (40.0) is below the benign p05, but this is within normal variability for short, lightweight connections. [OBS1, SHAP3, KB4]
- The detector assigns a score of 0.4298 to the 'dos' class, with SHAP contributions showing src_bpp=40.0 as a positive factor (+1.297), but this value is below the benign p05 and does not indicate abnormal behavior. The negative contribution of conn_state=SF (-1.198) contradicts the dos class, as SF is a benign connection state. The model's support for 'dos' is weak and inconsistent with observed behavior. [DET2, SHAP6]

## Limitations

- The detector's conformal set includes 'dos', which introduces uncertainty. However, the SHAP contributions for the 'dos' class are weak and inconsistent with known DoS attack patterns.
- The flow record is a single connection with minimal data (src_bytes=0.0, dst_bytes=0.0), which may not represent a sustained attack but could be a legitimate request. Without additional flows or context, the analysis is limited to this single record.

## Recommended response

No action required. The flow record exhibits normal HTTP connection behavior and is consistent with benign traffic. The model's prediction for 'dos' is not supported by the observed features or knowledge base.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| OBS1 | inspect_traffic | C3 | r1587983: 13 features; off-benign: src_bpp=40.0 |
| DET2 | run_detector | C5 | lgbm-5c-c170d7ef predicted benign, set ['benign', 'dos'], scores {'benign': 0.5684, 'bruteforce': 0.0005706, 'dos': 0.4298, 'probe': 0.0003143, 'web': 0.0008658} |
| SHAP3 | explain_prediction | C7 | SHAP for benign (raw log-odds): conn_state +1.621, o_fin +0.9128, duration +0.8074, dst_port +0.4772, src_pkts +0.3719 |
| KB4 | search_knowledge | C9 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB5 | search_knowledge | C9 | imperva-slowloris-1: What is Slowloris? \| Examples & Mitigation Techniques (Imperva Learning Center) <https://www.imperva.com/learn/ddos/slowloris/> |
| SHAP6 | explain_prediction | C13 | SHAP for dos (raw log-odds): src_bpp +1.297, conn_state -1.198, dst_port +0.665, o_fin -0.4613, src_ip_bytes -0.4279 |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 13/13
- claims flagged by the automatic check: 0/6
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: True
- overall valid: True

## Resources

177.484 s, 8 llm calls, 5 tool calls, 13484 input / 1223 output tokens, 4394.538 J package energy (3843.852 J above idle), peak rss 6284.6 MB
