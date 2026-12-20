# python -m agent.run --config config/base.yaml --case case04
# python -m agent.run --config config/base.yaml config/lean.yaml --all --repeat 2   (alternates configs per case)
# python -m agent.run --config config/lean.yaml --all --disable search_knowledge --tag diagnostic
import argparse, json, platform, time
import ollama, yaml
from agent.harness import Agent, Trace
from agent.check import check
from agent import report


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", nargs="+", default=["config/base.yaml"])
    ap.add_argument("--case", nargs="*", default=[])
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--cases", default="cases/cases.json")
    ap.add_argument("--repeat", type=int, default=1)
    ap.add_argument("--first", type=int, default=1, help="number of the first repeat")
    ap.add_argument("--disable", nargs="*", default=[], help="tools removed for a diagnostic run")
    ap.add_argument("--fail", nargs="*", default=[], help="tools that raise an injected fault")
    ap.add_argument("--tag", default="standard")
    ap.add_argument("--out", default="runs")
    ap.add_argument("-v", "--verbose", action="store_true", help="print each call as it happens")
    a = ap.parse_args()
    Trace.loud = a.verbose

    cfgs = [yaml.safe_load(open(f)) for f in a.config]
    cfg = cfgs[0]
    cases = json.load(open(a.cases))
    if not a.all:
        cases = [c for c in cases if c["case_id"] in a.case]
    if not cases:
        raise SystemExit("no cases selected")

    agent = Agent(cfg)
    agents = [agent] + [Agent(c, tools=agent.tools, meter=agent.meter) for c in cfgs[1:]]
    info = ollama.show(cfg["model"])
    # warm-up so model loading is not counted inside investigations
    ollama.chat(model=cfg["model"], messages=[{"role": "user", "content": "ok"}],
                options=cfg["options"], think=False, keep_alive=cfg["keep_alive"])
    idle = agent.meter.calibrate(10)
    env = {"model": cfg["model"], "digest": next((m.digest for m in ollama.list().models if m.model == cfg["model"]), None),
           "params": info.details.parameter_size, "quant": info.details.quantization_level,
           "host": platform.node(), "cpu": platform.processor() or platform.machine(),
           "python": platform.python_version(), "idle_watts": idle, "rapl": agent.meter.ok}
    print(json.dumps(env))

    for rep in range(a.first, a.first + a.repeat):
        for c in cases:
            for agent in agents:
                name = agent.cfg["name"] + ("" if a.tag == "standard" else f"-{a.tag}")
                d = f"{a.out}/{name}/r{rep}/{c['case_id']}"
                out = agent.investigate(c, d, disabled=a.disable, broken=a.fail, tag=a.tag)
                json.dump(env, open(f"{d}/env.json", "w"), indent=1)
                v = check(d)
                report.write(d)
                u = out["usage"]
                print(f"{name:<16} {c['case_id']} r{rep} {out['decision']:<21} {out['suspected_class']:<10} {out['status']:<10} "
                      f"valid={v['valid']} unsupported={v['unsupported_claims']}/{v['claims']} "
                      f"{u['seconds']:.0f}s {u['input_tokens']}+{u['output_tokens']}tok {u['joules']}J", flush=True)
                time.sleep(2)


if __name__ == "__main__":
    main()
