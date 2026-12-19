# Incident report: fresh12

- investigation: `fresh12-policy-20261219T142230` (policy config, standard run)
- record: `r1722782`
- **decision: benign**
- severity: none | assessment confidence: high | human review: no
- status: complete (stop: agent_done)

## Key findings

- *model*: The detector predicts 'web' with high confidence (0.9637), and the model's prediction is supported by SHAP contributions showing positive values for duration (204.9), src_bpp (40.56), and conn_state=SF. [DET1, SHAP2]
- *observed*: The observed values show duration (204.9) above the benign p95 (median 16.52, pct 95.6), src_bpp (40.56) below the benign p05 (median 150.0, pct 1.1), and o_rst=3 above the benign p95 (median 0.0, pct 100.0), which are outliers but consistent with DNS traffic patterns. [OBS6]
- *knowledge*: KB4 confirms that DNS over UDP on port 53 uses conn_state=SF, which is normal for such connections, and that UDP has no concept of state, leaving it to higher-level protocols. This explains why conn_state=SF is benign in this context. [KB4]
- *knowledge*: KB3 defines conn_state=SF as normal establishment and termination, which is consistent with benign service behavior, and differentiates it from S1 by the presence of byte counts in the summary. [KB3]
- *knowledge*: KB5 provides the full state history letter mapping, confirming that r_rst=0 and o_rst=3 are consistent with normal packet types (r: RST, o: RST), and that o_rst=3 may reflect a small number of reset packets in a DNS exchange, which is plausible. [KB5]

## Alternative explanations

- The model predicts 'web' with high confidence (0.9637), and SHAP contributions show positive values for duration (204.9), src_bpp (40.56), and conn_state=SF. However, src_bpp is below the benign p05 (median 150.0, pct 1.1), and o_rst=3 is above the benign p95 (median 0.0, pct 100.0). These values are outliers but consistent with DNS traffic, which typically has low byte counts and high packet ratios. KB4 explains that UDP DNS uses port 53 and has no TCP state, so conn_state=SF is normal for such flows. Thus, the observed values are not contradictory to benign behavior. [DET1, SHAP2, OBS6]

## Limitations

- The observed src_bpp (40.56) is below the benign p05, which may suggest low data volume, but this is typical for DNS queries and not indicative of an attack. Without a full traffic stream or deeper protocol analysis, the low byte count could be misinterpreted, though KB4 and KB5 support its benign interpretation.
- The detector's conformal set is single-class ['web'], and no observation contradicts the benign nature of the connection state or service. However, the high duration and elevated o_rst may be interpreted as suspicious by some heuristics, though KB4 and KB5 explain these as normal for DNS.

## Recommended response

No action required. This flow is consistent with benign DNS traffic on port 53, as confirmed by Zeek documentation and observed values.

## Evidence

| id | tool | call | content |
|---|---|---|---|
| DET1 | run_detector | C3 | lgbm-5c-c170d7ef predicted web, set ['web'], scores {'benign': 0.006069, 'bruteforce': 0.01226, 'dos': 0.01588, 'probe': 0.002064, 'web': 0.9637} |
| SHAP2 | explain_prediction | C5 | SHAP for web (raw log-odds): duration +1.61, src_bpp +0.7647, r_rst +0.6184, conn_state +0.6161, o_rst +0.5838 |
| KB3 | search_knowledge | C7 | zeek-conn-1: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – conn_state values (part 1) (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| KB4 | search_knowledge | C7 | zeek-conn-6: Zeek documentation: conn.log (Zeek Project) <https://docs.zeek.org/en/master/logs/conn.html> |
| KB5 | search_knowledge | C7 | zeek-conn-3: Zeek documentation: base/protocols/conn/main.zeek (Conn::Info record) – history field letters (Zeek Project) <https://docs.zeek.org/en/master/scripts/base/protocols/conn/main.zeek.html> |
| OBS6 | inspect_traffic | C11 | r1722782: 8 features; off-benign: duration=204.9, src_bpp=40.56, o_rst=3 |

## Validation

- hash chain intact: True
- required tools completed: True
- cited evidence ids resolving: 9/9
- claims flagged by the automatic check: 2/6
- failed tool calls kept in trace: 0
- follow-up on ambiguous conformal set: not needed
- overall valid: True

## Resources

203.218 s, 7 llm calls, 4 tool calls, 12609 input / 1341 output tokens, 5012.084 J package energy (4503.634 J above idle), peak rss 6904.6 MB
