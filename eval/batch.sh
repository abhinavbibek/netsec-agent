#!/bin/bash
# full evaluation: alternating configs, diagnostic, second repeat
set -x
py=.venv/bin/python
$py -m agent.run --config config/base.yaml config/lean.yaml --all
$py -m agent.run --config config/lean.yaml --all --disable search_knowledge --tag diagnostic
$py -m agent.run --config config/base.yaml config/lean.yaml --all --first 2
