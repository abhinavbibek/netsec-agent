# netsec-agent

A small local LLM agent that investigates intrusion alerts from the NetsLab-5GORAN-IDD dataset. It runs a LightGBM detector, explains the prediction with TreeSHAP, compares the flow with a benign reference, and looks up security knowledge. Every claim in its final assessment points to evidence produced by a logged tool call, and a validator checks those links.

Everything runs on a laptop CPU (Ryzen 7 PRO 4750U, 14 GiB usable RAM, no GPU) with Python 3.10. No cloud models or APIs are used.

Demo video: https://youtu.be/Wu5CA8de9qw · Sample investigation: [`sample/`](sample/)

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
sample/    one complete investigation (report, assessment, trace, evidence, check)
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

Kaggle: [netslabdemo/netslab-5g-oran-idd](https://www.kaggle.com/datasets/netslabdemo/netslab-5g-oran-idd), licence CC BY 4.0. Only the consolidated flow file is used, from the version last updated on 13 August 2025 (check the MD5 below). The download needs the Kaggle CLI (`pip install kaggle`) and an API token in `~/.kaggle/kaggle.json`; downloading the file from the web page works too.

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
.venv/bin/python -m eval.shapcheck   # pred_contrib against shap.TreeExplainer on 300 test rows
```

`data/proc/pool.parquet`, `models/`, `cases/` and `kb/` are committed, so the agent can be rerun without the raw csv. Running `ids.prep`, `ids.train`, `eval.cases` and `eval.plaus` again overwrites the committed `data/proc`, `models/` and `cases/` files; `kb/` was put together by hand from the sources in `kb/sources.md`. `ids.ablate` and `eval.stress` retrain their own models, so their "all features" rows differ slightly from `results/detector/metrics.json`.

## Run the agent

```
# one investigation
.venv/bin/python -m agent.run --config config/base.yaml --case case04

# rerun the sample investigation (-v prints each call as it happens) and validate it
.venv/bin/python -m agent.run --config config/clear.yaml --case case14 --out runs/rerun -v
.venv/bin/python -m agent.check runs/rerun/clear/r1/case14

# full evaluation: base and lean alternate case by case, two repeats
.venv/bin/python -m agent.run --config config/base.yaml config/lean.yaml --all --repeat 2

# diagnostic: knowledge tool disabled (still offered, every call fails)
.venv/bin/python -m agent.run --config config/lean.yaml --all --disable search_knowledge --tag diagnostic

.venv/bin/python -m eval.score runs/base runs/lean runs/lean-diagnostic
.venv/bin/python -m eval.figs

# extra: lean plus a deference reminder, on the cases where a single-class set was overruled
.venv/bin/python -m agent.run --config config/defer.yaml --case case05 case06 case07 case10 case11 case12 case13 --out runs

# decision rule test: lean and policy on 24 new cases, then policy on the first 24
.venv/bin/python -m agent.run --config config/lean.yaml config/policy.yaml --cases cases/fresh_cases.json --all --out runs/fresh
.venv/bin/python -m agent.run --config config/policy.yaml --all --out runs
.venv/bin/python -m eval.policy

# clearer tool output test: clear once on the first 24 cases, then score (blind audit sheet: results/agent/clear_audit.csv, key: clear_key.json)
.venv/bin/python -m agent.run --config config/clear.yaml --all --out runs
.venv/bin/python -m eval.clear
```

`eval/batch.sh` runs the main evaluation in one go (both configurations, both repeats and the diagnostic). For the results here, the second repeat was run in four chunks of six cases with Ollama restarted in between, because the runner's memory grew over a long batch (`results/agent/batch-r2.log`); the output folders are the same. The deference, decision-rule and clearer-output runs are the separate commands above. `eval.figs` writes the figures to `report/figs`.

Each investigation writes `trace.jsonl` (hash-chained call log), `evidence.json`, `assessment.json`, `check.json`, `report.md` and `env.json`.

## Results

24 held-out cases, base and lean alternating, two repeats each (96 runs), plus one diagnostic pass with the knowledge tool disabled. Lean differs from base only in what the LLM reads: short text cards instead of full JSON, and smaller defaults (5 SHAP features instead of 8, 2 passages instead of 3). Both have the same limits: 10 tool calls, 40k tokens and 600 s per investigation (`config/`). Full numbers in `results/agent/summary.json`, per run in `results/agent/per_case.csv`, raw traces and energy in `runs/`.

| | detector | rule | base | lean |
|---|---|---|---|---|
| accuracy (abstain counts as wrong) | 0.75 | 0.63 | 0.48 | 0.48 |
| accuracy when it decides (detector on the same runs) | 0.75 | 1.00 | 0.79 (0.86) | 0.66 (0.71) |
| abstain rate | 0 | 0.38 | 0.40 | 0.27 |
| benign runs called attack | 6/14 | 0/14 | 0/14 | 0/14 |
| runs complete / ids resolving | | | 48/48 / 100% | 48/48 / 100% |
| unsupported-claim rate (claims flagged by the validator) | | | 2.3% | 3.2% |
| input tokens per investigation | | | 17,749 | 10,347 |
| peak memory, mean (agent + Ollama, grows with Ollama uptime) | | | 7.3 GiB | 7.4 GiB |
| time per investigation | | | 324 s | 151 s |
| package energy per investigation | | | 8.01 kJ | 3.73 kJ |

A claim is flagged when it cites nothing, cites an id that does not exist, has a number that is not in its cited evidence, or cites the wrong kind of evidence; the rate is flagged claims over all claims. It cannot tell whether a claim means the right thing, which is what the claim-by-claim audit is for. In that audit of 43 claims from six runs (`results/agent/audit.csv`) no number was wrong but 22 claims had the wrong meaning, mostly alternatives and knowledge claims (7 of 8 wrong for each). How each of the six runs handled alternatives and uncertainty is in `results/agent/audit_alternatives.md`. In the diagnostic run without the knowledge tool (lean, one repeat) all 24 runs were marked incomplete, accuracy when decided fell from 0.66 to 0.54, one benign flow was called dos and the unsupported-claim rate rose to 5.5%. The prompt was left unchanged, so this tests a knowledge tool that keeps failing rather than an agent built without one.

"rule" needs no LLM: take the detector's class when its conformal set has one class, abstain otherwise. It cannot be wrong on these cases because of how they were picked; on the whole test split it is right on 99.3% of the flows it decides and calls 2% of benign flows an attack. The cases were picked so that three benign ones are detector errors, so the detector's 0.75 and its false alarms come from the selection, not from its test accuracy. With 24 cases none of the agent-vs-detector differences is statistically clear; intervals and tests are in `results/agent/extra.json` (`.venv/bin/python -m eval.extra`).

I also tried to cut the abstaining with a decision rule in the prompt (follow a one-class conformal set unless something in the flow contradicts it). The test and the success conditions were written down first (`results/agent/policy_plan.md`) and it ran next to lean on 24 new cases (`cases/fresh_cases.json`). It did not work: abstentions went from 6 to 3 but correct decisions went from 12 to 11, because the model called 10 attacks benign instead of 6. Numbers in `results/agent/policy.json` (`python -m eval.policy`).

A recent paper with a Qwen3-4B agent and an XGBoost detector (Hossain et al., arXiv:2612.06885) found that 16 of the agent's 18 overrides turned correct decisions into errors, and its two corrections came only in the lowest-confidence cases. I checked a careful version on the runs I already had, without new runs: keep the detector's call when it is sure of an attack, take the agent's attack call if it makes one, call a flow benign only when the detector is sure and the agent agrees, otherwise send it to a person. I worked this out after the runs. No false alarm and no missed attack on the first 24 cases, but 18 of 48 runs go to a person; on the new cases it got 15 of 24 right with one missed attack (a case whose label fails the protocol check) and 8 sent to a person. In both sets the decisions are the same as the simple rule (`two_keys` in `policy.json`). So the agent does not improve the decision; its value is the evidence and explanation.

Reading the claims, many of the mistakes looked like misreadings of the tool output, so I tried one more change: each tool adds a one-line reading in plain words (what the Zeek state and history mean, whether any payload moved, which class leads and by how much, which SHAP features push which way, and a note when a passage is about UDP but the flow is TCP). Plan written first (`results/agent/clear_plan.md`). On the 24 cases it got 11 right with 7 abstentions and no benign case called an attack, about the same as lean (12 and 11 right), though 7 or 8 decisions changed depending on the lean repeat, including a SYN flood and a TCP port scan that lean got right and clear called benign. It used about 20% more energy (4.46 kJ, 181 s), though it was not run alternately with lean, so that figure is rough. The plan also asks for a blind audit of lean and clear on the same 8 cases (runs mixed and stripped of anything that shows the version); the sheet is `results/agent/clear_audit.csv` and the key is `results/agent/clear_key.json`, which `eval.clear` uses to count it. Clear had the wrong meaning in 19 of 49 claims (39%) against 28 of 53 (53%) for lean. It was better on 6 of the 8 cases and worse on 2 (sign test p = 0.29, Fisher p = 0.17), so all three conditions in the plan were met but the drop is not significant. Alternatives and model claims got better while knowledge claims got worse (7 of 9 wrong against 5 of 8). These 8 cases are the ones whose errors led to this change, so the test is not independent. Numbers in `results/agent/clear.json`. The batch was interrupted once after case07 and resumed from case08; the cut-off case08 run was discarded and run again.

Detector on the full test split: accuracy 0.962, macro-F1 0.912, conformal coverage 0.980 at alpha 0.02 (`results/detector/`).

About 12% of unique attack test rows fail a basic protocol check, and for some subtypes most rows do. The labels look as if they were given per capture (the dataset page does not say): only 2.4% of rows labelled ICMP flood are ICMP and 12% of SSH brute-force rows are SSH (`results/detector/plausibility.json`). The report scores the agent on all cases and on the 16 cases whose label passes that check.

## Sample investigation

`sample/` is case14 from the clearer-output test (clear, repeat 1): a directory brute-force flow (HTTP to port 80 with an error status) that the detector calls web with a single-class set. It decides attack, web, and the validator passes all six of its claims, which says nothing about whether their meaning is right (`sample/audit.md`). Report, assessment, trace, evidence and check are all there.

The run is not bit-for-bit reproducible. Even at temperature 0 with a fixed seed, multi-threaded CPU inference and the server's state change the path now and then (1 decision in 24 changed between repeats). Rerunning case14 on a freshly started Ollama gave the same four tool calls and the same valid decision, with different wording (that rerun folder is not included; the command above repeats it). The investigation id uses local time (UTC+5:45) and the trace timestamps are UTC.

The `search_knowledge` description the model saw in these runs lists CISA among the sources, but no CISA passage was ever in the collection (`kb/sources.md`); I left the text unchanged so the runs can be repeated as they were.

## Development note

I used an AI coding assistant while writing the code, which the exercise allows. What to build and test, how to measure it and the conclusions are my own decisions.

## Models and licences

| component | source | licence |
|---|---|---|
| agent LLM | [`qwen3:4b-instruct-2507-q4_K_M`](https://ollama.com/library/qwen3:4b-instruct-2507-q4_K_M) via Ollama (digest `0edcdef34593…`; weights from [Qwen/Qwen3-4B-Instruct-2507](https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507)), 4.0B params, Q4_K_M; temperature 0, seed 42, 8k context (`config/*.yaml`) | Apache 2.0 |
| detector | LightGBM 4.7.0, trained here | MIT |
| explanation | TreeSHAP via LightGBM `pred_contrib` | MIT |
| retrieval | BM25 (`rank-bm25` 0.2.2), no embedding model | Apache 2.0 |
| model server | Ollama 0.32.15, started with `OLLAMA_NUM_PARALLEL=1 OLLAMA_MAX_LOADED_MODELS=1 ollama serve` | MIT |
| dataset | NetsLab-5GORAN-IDD | CC BY 4.0 |

Knowledge sources are listed in `kb/sources.md`. The code here is MIT licensed (`LICENSE`); the dataset and the quoted knowledge passages keep their own licences.

## Citation

Dataset: F. A. Zadeh, A. Civciss, V. Ravihansa, C. Sandeepa and M. Liyanage, "Descriptor: 5G Open Radio Access Network Multi-Modal Intrusion Detection Dataset (NetsLab-5GORAN-IDD)," IEEE Data Descriptions, vol. 2, pp. 348–357, 2025; and A. Civciss, V. Ravihansa, F. Abed Zadeh, C. Sandeepa and M. Liyanage, "Silent Signals, Loud Threats: Using dApps for Radio Signal Intelligence-based Intrusion Detection in 5G O-RAN," IEEE GLOBECOM 2025.
