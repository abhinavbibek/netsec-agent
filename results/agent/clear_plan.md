# clearer tool output, written before any run (2026-12-19)

why: in a claim-by-claim audit of six runs (results/agent/audit.csv) 20 of 43 claims had the
meaning wrong although every number was right. most errors were misreadings: zeek codes such as
OTH, RSTO and FfA defined wrongly, scores given the wrong word (0.68 "marginal", 0.43 "very low"),
the base "common in benign" flag at a 1% threshold, and udp passages used for tcp flows.

change (config/clear.yaml, everything else as lean, same prompt):
- inspect_traffic adds the meaning of conn_state and history (wording from kb passages
  zeek-conn-1..4), says when no payload moved, and describes categories as rare (<1%),
  uncommon (1-10%) or common (>=10%) in benign traffic with the percentage.
- run_detector adds one line: top class, its lead over the second, and whether the conformal set
  makes the detector confident or unsure.
- explain_prediction adds one line: the explained class's score and rank, that values are
  log-odds, and which listed features push towards or away from it.
- search_knowledge returns the same passages, with a note when a passage is about udp and the
  flow is tcp (or the other way round).
with clear off, base and lean outputs are byte-for-byte the same as before.

test:
- clear once on the 24 cases (runs/clear/r1), compared with lean r1 and r2.
- blind audit: lean r1 and clear on the same 8 cases (case04, case06, case09, case13, case16,
  case18, case22, case24), 16 runs copied to anonymous folders and mixed, audited with the same
  rules as results/agent/audit.csv by a reviewer who does not know which run is which.

counted as a success only if:
1. the share of claims with the meaning wrong is lower for clear than for lean on the 8 cases, and
2. strict accuracy on the 24 cases is not below lean's lower repeat (11 of 24), and
3. benign cases called attack do not go up (lean: 0).
also reported, whatever happens: abstentions, attacks called benign, complete runs, ids that
resolve, flagged claims, tokens, energy and time. energy is compared with lean runs from the main
batch, so it is only indicative. if it fails, it is reported as a failure.
