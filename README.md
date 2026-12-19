# netsec-agent

A small local LLM agent that investigates intrusion alerts from the NetsLab-5GORAN-IDD dataset. It runs a LightGBM detector, explains the prediction with TreeSHAP, compares the flow with a benign reference, and looks up security knowledge. Every claim in its final assessment points to evidence produced by a logged tool call, and a validator checks those links.

Everything runs on a laptop CPU (Ryzen 7 PRO 4750U, 14 GB RAM, no GPU). No cloud models or APIs are used.

Demo video: VIDEO_LINK · Sample investigation: [`sample/`](sample/)

## Layout

```
ids/       data prep, detector training, ablations
agent/     tools, harness, evidence cards, validator, report, cli
eval/      case selection and scoring
config/    base.yaml, lean.yaml, prompt.txt, plus defer.yaml, policy.yaml / prompt2.txt and clear.yaml (later fixes)
kb/        knowledge passages + sources
cases/     held-out cases (cases.json, fresh_cases.json) and hidden labels (scoring only)
models/    trained detector + metadata
results/   detector metrics, ablations, agent scores, energy logs
runs/      traces, evidence, assessments, reports, validation per investigation
sample/    one complete investigation (report, assessment, trace, check, hand notes)
```

## Setup

```
python3 -m virtualenv .venv            # or python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
ollama pull qwen3:4b-instruct-2507-q4_K_M
```

Energy is read from the CPU package RAPL counter. On Linux it is root-only by default:

```
sudo chmod o+r /sys/class/powercap/intel-rapl:0/energy_uj   # resets on reboot
```

Without it the agent still runs and energy fields are null.

## Data

Kaggle: `netslabdemo/netslab-5g-oran-idd`, licence CC BY 4.0. Only the consolidated flow file of the newest version is used:

```
kaggle datasets download netslabdemo/netslab-5g-oran-idd -f Network_Dataset.csv -p data/raw
unzip data/raw/Network_Dataset.csv.zip -d data/raw     # if kaggle zips it
md5sum data/raw/Network_Dataset.csv                    # 68d0a0c964a1134aca5bd1a287170315
```

1,723,817 Zeek flow records, 26 columns. The file has no timestamp or session id and its rows are shuffled, so a run-disjoint split is not possible; see the report for how duplicates and identifiers are handled.

## Train and evaluate the detector

```
.venv/bin/python -m ids.prep      # dedupe, group split by feature hash, benign reference (train only)
.venv/bin/python -m ids.train     # lightgbm, test metrics, mondrian conformal sets, test scores
.venv/bin/python -m ids.ablate    # naive split, ip features, 6 classes
.venv/bin/python -m ids.weights   # class weights tried, scored on validation
.venv/bin/python -m eval.cases    # fixed held-out cases + label-free pool for the tools
.venv/bin/python -m eval.cases --seed 8 --name fresh   # second set of 24 for the decision-rule test
.venv/bin/python -m eval.plaus    # can each flow even be the attack its label names?
.venv/bin/python -m eval.stress   # shortcut features and attacks left out of training
.venv/bin/python -m eval.single   # how often a single-class conformal set is right, per class
```

`data/proc/pool.parquet`, `models/` and `kb/` are committed, so the agent can be rerun without the raw csv.

## Run the agent

```
# one investigation
.venv/bin/python -m agent.run --config config/base.yaml --case case04

# rerun the sample investigation (-v prints each call as it happens) and validate it
.venv/bin/python -m agent.run --config config/clear.yaml --case case14 --out runs/rerun -v
.venv/bin/python -m agent.check runs/rerun/clear/r1/case14

# full evaluation: base and lean alternate case by case, two repeats
.venv/bin/python -m agent.run --config config/base.yaml config/lean.yaml --all --repeat 2

# diagnostic: knowledge tool removed
.venv/bin/python -m agent.run --config config/lean.yaml --all --disable search_knowledge --tag diagnostic

.venv/bin/python -m eval.score runs/base runs/lean runs/lean-diagnostic
.venv/bin/python -m eval.figs

# extra: lean plus a deference reminder, on the cases where a single-class set was overruled
.venv/bin/python -m agent.run --config config/defer.yaml --case case05 case06 case07 case10 case11 case12 case13 --out runs

# decision rule test: lean and policy on 24 new cases, then policy on the first 24
.venv/bin/python -m agent.run --config config/lean.yaml config/policy.yaml --cases cases/fresh_cases.json --all --out runs/fresh
.venv/bin/python -m agent.run --config config/policy.yaml --all --out runs
.venv/bin/python -m eval.policy

# clearer tool output test: clear once on the first 24 cases, then score (the blind audit is in results/agent/clear_audit.csv)
.venv/bin/python -m agent.run --config config/clear.yaml --all --out runs
.venv/bin/python -m eval.clear
```

`eval/batch.sh` runs the main evaluation in one go (both configurations, both repeats and the diagnostic); the deference, decision-rule and clearer-output runs are the separate commands above.

Each investigation writes `trace.jsonl` (hash-chained call log), `evidence.json`, `assessment.json`, `check.json`, `report.md` and `env.json`.

## Results

24 held-out cases, base and lean alternating, two repeats each (96 runs), plus one diagnostic pass with the knowledge tool removed. Full numbers in `results/agent/summary.json`, per run in `results/agent/per_case.csv`, raw traces and energy in `runs/`.

| | detector | rule | base | lean |
|---|---|---|---|---|
| accuracy (abstain counts as wrong) | 0.75 | 0.63 | 0.48 | 0.48 |
| accuracy when it decides | 0.75 | 1.00 | 0.79 | 0.66 |
| abstain rate | 0 | 0.38 | 0.40 | 0.27 |
| benign runs called attack | 6/14 | 0/14 | 0/14 | 0/14 |
| runs complete / ids resolving | | | 48/48 / 100% | 48/48 / 100% |
| claims flagged by the checker | | | 2.3% | 3.2% |
| time per investigation | | | 324 s | 151 s |
| package energy per investigation | | | 8.01 kJ | 3.73 kJ |

"rule" needs no LLM: take the detector's class when its conformal set has one class, abstain otherwise. The cases were picked so that three benign ones are detector errors, so the detector's 0.75 and its false alarms come from the selection, not from its test accuracy. With 24 cases none of the agent-vs-detector differences is tight; intervals and tests are in `results/agent/extra.json` (`python -m eval.extra`).

I also tried to cut the abstaining with a decision rule in the prompt (follow a one-class conformal set unless something in the flow contradicts it). The test and the success conditions were written down first (`results/agent/policy_plan.md`) and it ran next to lean on 24 new cases (`cases/fresh_cases.json`). It did not work: abstentions went from 6 to 3 but correct decisions went from 12 to 11, because the model called 10 attacks benign instead of 6. Numbers in `results/agent/policy.json` (`python -m eval.policy`).

A recent paper with the same 4B model (Hossain et al., arXiv:2612.06885) found the same thing with a different detector and suggests letting the agent overrule only when the detector is unsure. I checked a careful version on the runs I already had, without new runs: keep the detector's call when it is sure of an attack, call a flow benign only when the detector is sure and the agent agrees, otherwise send it to a person. No false alarm and no missed attack on the first 24 cases, but 18 of 48 runs go to a person, and the decisions are the same as the simple rule. So the agent does not improve the decision; its value is the evidence and explanation.

Reading the claims, many of the mistakes looked like misreadings of the tool output, so I tried one more change: each tool adds a one-line reading in plain words (what the Zeek state and history mean, whether any payload moved, which class leads and by how much, which SHAP features push which way, and a note when a passage is about UDP but the flow is TCP). Plan written first (`results/agent/clear_plan.md`). On the 24 cases it got 11 right with 7 abstentions and no benign case called an attack, about the same as lean (12 and 11 right), though 7 decisions changed. It costs about 20% more energy (4.46 kJ, 181 s). The plan also asks for a blind audit of lean and clear on the same 8 cases (runs mixed and stripped of anything that shows the version); the sheet is `results/agent/clear_audit.csv` and the key is `results/agent/clear_key.json`, and `eval.clear` counts it once every row is filled in. Numbers in `results/agent/clear.json`. The batch was interrupted once after case07 and resumed from case08; the cut-off case08 run was discarded and run again.

Detector on the full test split: accuracy 0.962, macro-F1 0.912, conformal coverage 0.980 at alpha 0.02 (`results/detector/`).

Many attack labels do not fit their flow. The labels look as if they were given per capture (the dataset page does not say): only 2.4% of rows labelled ICMP flood are ICMP and 12% of SSH brute-force rows are SSH (`results/detector/plausibility.json`). The report scores the agent on all cases and on the 16 cases whose label passes that check.

## Sample investigation

`sample/` is case14 from the clearer-output test (clear, repeat 1): a directory brute-force flow (HTTP to port 80 with an error status) that the detector calls web with a single-class set. The agent names the one value outside the benign range (`http_status_error=1`, above the benign 95th percentile), quotes the detector and SHAP values and decides attack, web. Report, assessment, trace, evidence and check are all there.

The run is not bit-for-bit reproducible. Even at temperature 0 with a fixed seed, multi-threaded CPU inference and the server's state change the path now and then (1 decision in 24 changed between repeats). Rerunning case14 on a freshly started Ollama gave the same four tool calls and the same valid decision, with different wording.

## Development note

I used an AI coding assistant while writing the code, which the exercise allows. What to build and test, how to measure it and the conclusions are my own decisions.

## Models and licences

| component | source | licence |
|---|---|---|
| agent LLM | `qwen3:4b-instruct-2507-q4_K_M` via Ollama ([Qwen/Qwen3-4B-Instruct-2507](https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507)), 4.0B params, Q4_K_M | Apache 2.0 |
| detector | LightGBM 4.7.0, trained here | MIT |
| explanation | TreeSHAP via LightGBM `pred_contrib` | MIT |
| retrieval | BM25 (`rank-bm25` 0.2.2), no embedding model | Apache 2.0 |
| model server | Ollama 0.32.15, started with `OLLAMA_NUM_PARALLEL=1 OLLAMA_MAX_LOADED_MODELS=1 ollama serve` | MIT |
| dataset | NetsLab-5GORAN-IDD | CC BY 4.0 |

Knowledge sources are listed in `kb/sources.md`. The code here is MIT licensed (`LICENSE`); the dataset and the quoted knowledge passages keep their own licences.

## Citation

Dataset: A. Civciss, V. Ravihansa, F. Abed Zadeh, C. Sandeepa and M. Liyanage, "Silent Signals, Loud Threats: Using dApps for Radio Signal Intelligence-based Intrusion Detection in 5G O-RAN," IEEE GLOBECOM 2025.
