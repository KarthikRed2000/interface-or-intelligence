"""Command-line entry point.

    ifbench tasks                          # list tasks and recompute ground truth
    ifbench run --plan pilot               # run a plan from configs/experiment.toml
    ifbench run --plan haiku_full --dry-run   # show what would run and the projected cost
    ifbench estimate                       # projected cost of every plan from logged episodes
    ifbench analyze                        # tables, hypothesis tests and figures

Results go to results/episodes.jsonl (one line per episode) and
results/transcripts/<key>.json. Finished episodes are skipped on rerun.
"""
from __future__ import annotations

import argparse
import json
import random
import sys
import threading
import tomllib
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import asdict
from pathlib import Path

from .agent import run_episode
from .budget import Budget, Price
from .models import load_model_configs, make_client
from .tasks import TASKS, TASKS_BY_ID, load_ground_truth, save_ground_truth

ROOT = Path(__file__).resolve().parents[2]
EXPERIMENT = ROOT / "configs" / "experiment.toml"
RESULTS = ROOT / "results"
EPISODES = RESULTS / "episodes.jsonl"

# Used by `estimate` before any pilot data exists (tokens per episode; deliberately pessimistic).
PRIOR_TOKENS = {"input": 6000, "cache_read": 25000, "cache_write": 8000, "output": 4000}


def load_experiment() -> dict:
    with open(EXPERIMENT, "rb") as f:
        return tomllib.load(f)


def episode_key(model, cond, fam, task_id, rep) -> str:
    return f"{model}__{cond}__{fam}__{task_id}__r{rep}"


def plan_episodes(plan: dict, seed: int = 0) -> list[tuple]:
    task_ids = [t.id for t in TASKS] if plan["tasks"] == "all" else list(plan["tasks"])
    eps = []
    for rep in range(plan["reps"]):
        block = [(m, c, f, t, rep) for m in plan["models"] for c in plan["conditions"]
                 for f in plan["familiarity"] for t in task_ids]
        # Shuffle within each repetition so a run cut short by the budget stays balanced.
        random.Random(seed + rep).shuffle(block)
        eps.extend(block)
    return eps


def done_keys() -> set[str]:
    if not EPISODES.exists():
        return set()
    keys = set()
    for line in EPISODES.read_text().splitlines():
        r = json.loads(line)
        if r["status"] not in ("budget", "error"):  # failed infrastructure -> retry
            keys.add(episode_key(r["model"], r["condition"], r["familiarity"], r["task_id"], r["rep"]))
    return keys


def prices() -> dict[str, Price]:
    return {k: Price(**v["price"]) for k, v in load_model_configs().items()}


def observed_cost_per_episode() -> dict[str, float]:
    if not EPISODES.exists():
        return {}
    acc: dict[str, list[float]] = {}
    for line in EPISODES.read_text().splitlines():
        r = json.loads(line)
        if r["status"] not in ("budget", "error"):
            acc.setdefault(r["model"], []).append(r["cost_usd"])
    return {m: sum(v) / len(v) for m, v in acc.items() if v}


def projected_cost(episodes: list[tuple]) -> tuple[float, dict]:
    obs, pr = observed_cost_per_episode(), prices()
    per = {}
    for m in {e[0] for e in episodes}:
        if m in obs:
            per[m] = (obs[m], "observed")
        else:
            p = pr[m]
            prior = (PRIOR_TOKENS["input"] * p.input + PRIOR_TOKENS["cache_read"] * p.cache_read
                     + PRIOR_TOKENS["cache_write"] * p.cache_write + PRIOR_TOKENS["output"] * p.output) / 1e6
            per[m] = (prior, "prior guess")
    return sum(per[e[0]][0] for e in episodes), per


# ---------------------------------------------------------------- commands

def cmd_tasks(_args) -> None:
    save_ground_truth()
    gt = load_ground_truth()
    for t in TASKS:
        print(f"{t.id:28s} {t.failure_mode:7s} {t.category:16s} {gt[t.id]}")
    print(f"\n{len(TASKS)} tasks; {sum(t.failure_mode == 'silent' for t in TASKS)} silent-failure traps.")


def cmd_estimate(_args) -> None:
    exp = load_experiment()
    for name, plan in exp["plans"].items():
        eps = plan_episodes(plan)
        todo = [e for e in eps if episode_key(*e) not in done_keys()]
        cost, per = projected_cost(todo)
        detail = ", ".join(f"{m}: ${c:.4f}/ep ({src})" for m, (c, src) in per.items())
        print(f"{name:12s} {len(eps):5d} episodes, {len(todo):5d} to do, ~${cost:6.2f}   [{detail}]")
    b = exp["budget"]
    budget = Budget(b["cap_usd"], ROOT / b["ledger"])
    print(f"\nspent so far ${budget.spent:.4f} of cap ${budget.cap:.2f}")


def cmd_run(args) -> None:
    exp = load_experiment()
    plan = dict(exp["plans"][args.plan])
    if args.models:
        plan["models"] = args.models.split(",")
    eps = [e for e in plan_episodes(plan, args.seed) if episode_key(*e) not in done_keys()]
    if args.limit:
        eps = eps[: args.limit]
    b = exp["budget"]
    budget = Budget(b["cap_usd"], ROOT / b["ledger"])
    cost, per = projected_cost(eps)
    print(f"plan {args.plan}: {len(eps)} episodes to run; projected ~${cost:.2f}; "
          f"budget left ${budget.remaining:.2f}")
    for m, (c, src) in per.items():
        print(f"  {m}: ${c:.4f} per episode ({src})")
    if args.dry_run:
        return
    if cost > budget.remaining and not args.force:
        sys.exit("Projected cost exceeds the remaining budget. Shrink the plan, or pass --force to run "
                 "until the cap stops it (episodes are shuffled, so a partial run stays balanced).")

    gt = load_ground_truth()
    pr = prices()
    clients = {m: make_client(m) for m in plan["models"]}
    a = dict(exp["agent"])
    if "max_turns" in plan:      # sensitivity plans override the turn limit (use a model alias for distinct keys)
        a["max_turns"] = plan["max_turns"]
    (RESULTS / "transcripts").mkdir(parents=True, exist_ok=True)
    lock = threading.Lock()
    stop = threading.Event()
    counters = {"done": 0, "correct": 0, "cost": 0.0}

    def work(ep):
        if stop.is_set():
            return None
        m, c, f, t, rep = ep
        task = TASKS_BY_ID[t]
        res, transcript = run_episode(clients[m], pr[m], budget, task, gt[t], c, f, rep, a["max_turns"],
                                      a["exec_timeout_s"], a["max_output_chars"], a["docs_top_k"])
        key = episode_key(m, c, f, t, rep)
        with lock:
            with open(EPISODES, "a") as fh:
                fh.write(json.dumps(asdict(res)) + "\n")
            (RESULTS / "transcripts" / f"{key}.json").write_text(json.dumps(transcript, indent=1, default=str))
            counters["done"] += 1
            counters["correct"] += res.correct
            counters["cost"] += res.cost_usd
            print(f"[{counters['done']}/{len(eps)}] {key:55s} {res.status:9s} "
                  f"{'OK ' if res.correct else 'BAD'} ${res.cost_usd:.4f}  total ${budget.spent:.3f}", flush=True)
        if res.status == "budget":
            stop.set()
        return res

    with ThreadPoolExecutor(max_workers=args.concurrency) as pool:
        for fut in as_completed([pool.submit(work, e) for e in eps]):
            fut.result()
    print(f"\nfinished {counters['done']} episodes, {counters['correct']} correct, "
          f"run cost ${counters['cost']:.4f}, total spent ${budget.spent:.4f}")
    if stop.is_set():
        print("Stopped early: budget cap reached.")


def cmd_export(_args) -> None:
    """Write artifacts/: every prompt and tool schema, the task set with ground truth, and the traces."""
    import tarfile

    from .agent import CONDITIONS, NUDGE, RUN_PYTHON, SEARCH_DOCS, SUBMIT, build_system, build_user
    out = ROOT / "artifacts"
    out.mkdir(exist_ok=True)
    gt = load_ground_truth()
    L = ["# Prompts, tools and tasks", "", "Generated by `ifbench export` from `src/ifbench/agent.py`, "
         "`src/ifbench/obfuscation.py` and `src/ifbench/tasks.py`.", "", "## System prompts (one per cell)", ""]
    for c, spec in CONDITIONS.items():
        for fam in ("familiar", "obfuscated"):
            L += [f"### Condition {c} ({spec['library']}, docs={'on' if spec['docs'] else 'off'}), {fam}", "",
                  "```text", build_system(spec["library"], fam == "obfuscated", spec["docs"]), "```", ""]
    L += ["## Tools", "", "`search_docs` is offered only in conditions B and D.", ""]
    for t in (RUN_PYTHON, SEARCH_DOCS, SUBMIT):
        L += [f"### {t.name}", "", t.description, "", "```json", json.dumps(t.parameters, indent=1), "```", ""]
    L += ["## Nudge (sent once if the model replies without a tool call)", "", "```text", NUDGE, "```", "",
          "## Tasks (user prompt, failure mode, ground truth)", ""]
    for t in TASKS:
        L += [f"### {t.id}  [{t.category}; failure mode: {t.failure_mode}; grader: {t.grader}]", "",
              "```text", build_user(t), "```", f"Ground truth: `{json.dumps(gt[t.id])}`", ""]
    (out / "prompts_and_tasks.md").write_text("\n".join(L))
    tdir = RESULTS / "transcripts"
    with tarfile.open(out / "transcripts.tar.gz", "w:gz") as tar:
        tar.add(tdir, arcname="transcripts")
    print(f"wrote {out}/prompts_and_tasks.md and {out}/transcripts.tar.gz "
          f"({(out / 'transcripts.tar.gz').stat().st_size / 1e6:.1f} MB, {len(list(tdir.iterdir()))} traces)")


def cmd_analyze(args) -> None:
    from .analysis import main as analyze_main
    analyze_main(EPISODES, RESULTS / "analysis", n_boot=args.n_boot, weak=args.weak, strong=args.strong,
                 ladder=[m for m in (args.ladder or "").split(",") if m])


def load_dotenv(path: Path = ROOT / ".env") -> None:
    """Read KEY=VALUE lines from the project's .env (git-ignored) without overriding the shell."""
    import os

    if not path.exists():
        return
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.removeprefix("export ").strip()
        os.environ.setdefault(key, value.strip().strip("'\""))


def main(argv=None) -> None:
    load_dotenv()
    p = argparse.ArgumentParser(prog="ifbench")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("tasks").set_defaults(fn=cmd_tasks)
    sub.add_parser("estimate").set_defaults(fn=cmd_estimate)
    r = sub.add_parser("run")
    r.add_argument("--plan", required=True)
    r.add_argument("--models", help="override the plan's models, comma-separated (e.g. mock or local)")
    r.add_argument("--concurrency", type=int, default=4)
    r.add_argument("--limit", type=int, help="run at most N episodes")
    r.add_argument("--seed", type=int, default=0)
    r.add_argument("--dry-run", action="store_true")
    r.add_argument("--force", action="store_true", help="start even if the projection exceeds the budget")
    r.set_defaults(fn=cmd_run)
    sub.add_parser("export", help="write artifacts/ (prompts, tasks, traces archive)").set_defaults(fn=cmd_export)
    an = sub.add_parser("analyze")
    an.add_argument("--n-boot", type=int, default=2000)
    an.add_argument("--weak", default="haiku", help="model name treated as the weaker tier")
    an.add_argument("--strong", default="sonnet", help="model name treated as the stronger tier")
    an.add_argument("--ladder", default=None,
                    help="models weakest to strongest, comma-separated (default: ordered by raw-RDKit success)")
    an.set_defaults(fn=cmd_analyze)
    args = p.parse_args(argv)
    args.fn(args)


if __name__ == "__main__":
    main()
