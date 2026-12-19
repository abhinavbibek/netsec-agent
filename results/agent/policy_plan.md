# decision rule experiment, written before any run (2026-12-19)

why: in the main runs the agent abstained on clean cases where the detector had a single-class set
(case06, case11, case12). its own reasons followed my final instruction "if the evidence cannot
confirm an attack, decide insufficient_evidence". a single flow almost never confirms an attack.
telling it the detector's reliability afterwards (config/defer.yaml) changed 0 of 7 decisions.

change (config/policy.yaml, everything else as lean):
- config/prompt2.txt swaps one judging bullet for a decision rule: follow a single-class conformal
  set unless an observation contradicts it; abstain only when a multi-class set stays unclear.
  the reliability numbers in it (99.3%, 57.1%) come from the validation split.
- the final instruction (ASK_POLICY in agent/harness.py) says the same.

test:
- cases/fresh_cases.json: 24 new cases, same plan as eval/cases.py, seed 8, no record shared with
  the first set. never looked at before these runs.
- fresh set: lean and policy alternate case by case, one repeat each (runs/fresh/).
- first set: policy once (runs/policy/), compared with lean r1 and r2.
- fresh ollama server every few cases, as in the main runs.

counted as a success only if, on the fresh set, policy against lean:
1. abstains less (fewer insufficient_evidence decisions), and
2. strict accuracy goes up, and
3. benign cases called attack do not go up.
also reported, whatever happens: accuracy on the cases whose label passes the protocol check,
validity, unsupported-claim flags, energy and time. if it fails, it is reported as a failure.

correction (2026-12-19, after the runs): the deference reminder changed 1 of 7 decisions (case12, insufficient_evidence to benign), not 0; none ended in line with the detector. the plan above is otherwise unchanged.
