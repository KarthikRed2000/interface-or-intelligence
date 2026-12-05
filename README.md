# ifbench: interface design vs. model choice for LLM agents using RDKit

CS 839 (AI Agents for Science) project. Question: for an LLM agent that writes Python against a
scientific library, does the library's interface (API surface, error messages, documentation) change
task success as much as switching to a stronger model?

- **H1** A good interface raises success about as much as moving up one model tier.
- **H2** Interface gains are largest for weaker models, and on tasks where the raw library fails silently.
- **H3** Documentation lookup matters little for a familiar library, and a lot for an unfamiliar (obfuscated) one.

## Submission contents (CS 839 deliverables)

| Deliverable | Where |
|---|---|
| Final report (5 pages) | `paper/report.pdf` (source: `paper/report.tex`, `paper/references.bib`; build with `cd paper && tectonic report.tex`) |
| Findings summary (longer, informal) | `REPORT.md` |
| Code | `src/` (benchmark, wrapper, obfuscation, sandbox, harness, analysis), `tests/` |
| Prompts and tool schemas | `artifacts/prompts_and_tasks.md` (every system prompt, the tools, the nudge) |
| Task definitions and ground truth | `src/ifbench/tasks.py`, `data/ground_truth.json`, also listed in `artifacts/prompts_and_tasks.md` |
| Traces | `artifacts/transcripts.tar.gz` (one JSON trace per episode; unpacked copies live in the git-ignored `results/transcripts/`) |
| Per-episode results | `results/episodes.jsonl` (outcome, tokens, cost, turns, latency, errors, events) |
| Analysis outputs | `results/analysis/` (`report.md`, CSVs, figures) |

Regenerate everything from the logged episodes (no API calls):

```bash
ifbench analyze --weak luna --strong sol --ladder mini4o,mini41,nano,luna,sol
ifbench export        # rewrites artifacts/prompts_and_tasks.md and artifacts/transcripts.tar.gz
```

### What was written for this project and what was reused

- **Written for this project:**
  - the 42-task benchmark, with trap tags, ground truth and graders (`tasks.py`, `grading.py`)
  - the `chemtools` wrapper
  - the `molkit`/`labkit` obfuscation layer
  - the sandbox
  - the docs search index
  - the model clients, the agent loop, the budget guard, and the analysis and figures
- **Reused:** RDKit 2025.9.3 (all chemistry), the OpenAI and Anthropic Python SDKs, pandas,
  NumPy and matplotlib. The agents under study are OpenAI models accessed through the API.
- **AI assistance:** the code and a first draft of the report were written with Claude Code
  (Claude Opus 5.5) under the team's direction, and reviewed by the team.

## Design

The agent always writes Python that runs in a sandbox. Only the library changes.

| Condition | Library | Docs tool |
|---|---|---|
| A | raw RDKit | no |
| B | raw RDKit | `search_docs` |
| C | `chemtools` wrapper | no |
| D | `chemtools` wrapper | `search_docs` |

Each condition also runs on an **obfuscated** copy of its library: `molkit` for RDKit (e.g.
`Chem.MolFromSmiles` → `molkit.struct.read_line`, `Descriptors.MolWt` → `molkit.calc.mass_avg`,
`mol.GetNumAtoms()` → `s.n_nodes()`) and `labkit` for chemtools. This simulates an in-house library
the model has never seen.

Models: `claude-haiku-5-5` on the full grid, `claude-sonnet-5-5` on A and D only, and optionally a
local model through any OpenAI-compatible server.

## Setup

```bash
python3.12 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest -q                       # ~5 s, no API calls
export ANTHROPIC_API_KEY=...    # only needed for real runs
```

RDKit is pinned to 2025.9.3, because 2026.09.x crashes in `MurckoDecompose` ("bad any cast").

## Running (in this order)

```bash
ifbench tasks                              # list the tasks and recompute data/ground_truth.json
ifbench run --plan pilot --models mock     # free end-to-end check of the whole pipeline
rm -rf results                             # discard the mock results

ifbench run --plan pilot                   # ~$2: 48 real episodes, Haiku + Sonnet
ifbench estimate                           # projections now use the measured cost per episode
ifbench run --plan haiku_full              # ~$3 projected
ifbench run --plan sonnet_AD               # ~$10 projected; check `estimate` first
ifbench analyze                            # tables + figures in results/analysis/
```

Runs can be resumed: finished episodes are skipped, and failed ones (API error, budget) are retried.
Pilot episodes have the same keys as the main plans, so they count toward the final data.

### Cost control

- `configs/experiment.toml` → `[budget] cap_usd = 18` is a hard cap, shared by all runs and
  persisted in `results/spend.json`. Before each API call, the worst case for that call (input +
  `max_tokens` of output) must fit under the cap.
- `ifbench run` refuses to start if the projected cost exceeds the remaining budget (`--force`
  overrides). Episodes run shuffled within each repetition, so a run that the cap cuts short still
  covers every cell evenly.
- Levers if money runs short, in order: Sonnet `reps = 1` (already set), fewer tasks in
  `sonnet_AD`, `effort = "low"` in `configs/models.toml` (applied to both models, so the comparison stays fair).
- Prompt caching is on. The Haiku cache prices in `configs/models.toml` are assumed (1.25× and 0.1× of
  input); check them against the pricing page.
- Haiku 5.5 and Sonnet 5.5 both run with adaptive thinking at `effort = "medium"`. Sonnet's default
  is `high`, so it is pinned to keep the tiers comparable. Thinking tokens are billed as output.

### Running with OpenAI instead of Claude

`configs/models.toml` has an OpenAI pair priced exactly like the Claude pair, so the budget plan is
unchanged: `luna` = `gpt-6-luna` ($0.10 / $0.50 per M tokens, like Haiku) and `sol` = `gpt-6.2-sol`
($2 / $10, like Sonnet). Prices are from developers.openai.com/api/docs/pricing, checked 2026-12-04.

```bash
export OPENAI_API_KEY=...                  # in your shell only; never commit it or write it in a config
ifbench run --plan openai_pilot --limit 1  # one episode (< $0.01) to confirm the API accepts the requests
ifbench run --plan openai_pilot            # ~$2
ifbench estimate
ifbench run --plan luna_full               # ~$3 projected
ifbench run --plan sol_full                # all four conditions, 3 reps: ~$6 at measured cost
ifbench analyze --weak luna --strong sol   # writes results/analysis/report.md
```

**Model ladder (escapes the ceiling).** luna and sol are near 100% everywhere, so three weaker,
cheaper models are added as lower rungs: `mini4o` (gpt-4o-mini), `mini41` (gpt-4.1-mini) and
`nano` (gpt-5-nano, reasoning "low"). The `*_t20` aliases are the same models, used by the
20-turn sensitivity plan (a plan may set `max_turns`; the alias keeps those episodes separate).

```bash
ifbench run --plan ladder_pilot            # condition A only: is each model below the ceiling? (~$0.60)
ifbench run --plan ladder_full             # all conditions, 3 reps (~$5)
ifbench run --plan turns20 --force         # A and D, obfuscated, max_turns = 20 (~$1)
ifbench analyze --weak luna --strong sol --ladder mini4o,mini41,nano,luna,sol
```

The ladder analysis adds `ladder.png` (success by model × condition), `frontier.png` (cost vs
success), `ladder.csv`, `tier_equivalence.csv` (weaker model + interface vs stronger model raw) and
`outcomes.csv` (correct / wrong answer / out of turns).

OpenAI's Chat Completions endpoint rejects function tools combined with reasoning on GPT-6, so these
models use the Responses API (`models/openai_responses.py`). It runs statelessly (`store=False`) and
replays the encrypted reasoning items each turn. The key can also live in the git-ignored `.env`
(`OPENAI_API_KEY=...`), which `ifbench` reads at startup.

The cap is shared across providers. The ledger in `results/spend.json` counts every model, so don't run
both the Claude and the OpenAI grids unless you raise `cap_usd` deliberately.

### Local model

Edit `[models.local]` in `configs/models.toml` (e.g. Ollama `qwen3:8b` at
`http://localhost:11434/v1`, or vLLM with `--enable-auto-tool-choice`), then
`ifbench run --plan haiku_full --models local` and `ifbench analyze --weak local --strong haiku`.

## Repository layout

```
configs/models.toml        model registry and prices (add models here, no code changes)
configs/experiment.toml    agent limits, budget cap, run plans
data/ground_truth.json     generated by `ifbench tasks`
src/chemtools/             the "good interface" wrapper
src/ifbench/
  tasks.py                 42 tasks (34 single-step + 8 hard) with ground truth and failure-mode tags
  obfuscation.py           molkit/labkit: renaming, object proxies, docstring rewriting, output sanitizer
  sandbox/worker.py        persistent Python session: import guards, help() off, output capture
  sandbox/executor.py      host side: timeouts, restarts, truncation, no API keys in the child env
  docs.py                  search_docs: BM25 over the same API surface in familiar and obfuscated form
  models/                  anthropic_client.py, openai_compat.py, openai_responses.py, mock.py behind one interface
  agent.py                 system prompt, tools, episode loop, per-episode metrics
  budget.py                hard USD cap
  grading.py               lenient answer parsing, strict comparison (SMILES compared canonically)
  analysis.py              success rates, H1-H3 contrasts with task-bootstrap CIs, figures
  run.py                   CLI
tests/                     every task solved with chemtools, leak checks, sandbox, grader, analysis
paper/                     the 5-page final report (LaTeX)
artifacts/                 prompts, tasks and the traces archive (from `ifbench export`)
```

## What makes chemtools the "good" interface

- **Fails loudly.** `parse("C1CC")` raises `InvalidSmilesError: ... ring-closure label(s) ['1'] opened but
  never closed`, where RDKit returns `None`. Bad SMARTS and failed reactions also raise.
- **Plain values.** Functions take SMILES strings and return numbers, strings, lists and dicts.
- **Defaults that match the common intent, stated in the docstring.** `atom_count` includes
  hydrogens; `stereocenters` includes unassigned centers; `tanimoto_similarity` defaults to ECFP4
  (radius 2); `run_reaction` returns unique products; `lipinski` uses Lipinski's original definitions.

## Tasks

`ifbench tasks` prints them all. 42 tasks: 34 single-step tasks plus a hard tier of 8 multi-step
pipelines over a messy compound library (salts, unspecified stereo, invalid entries, a reaction grid
where some pairs don't react). The hard tier was added after the pilot showed near-ceiling success.
Each task is tagged with its failure mode under raw RDKit:

- **silent** (17): the obvious RDKit call gives a plausible wrong answer with no error. Examples:
  `GetNumAtoms()` excludes hydrogens, `MolWt` includes the counter-ion, `FindMolChiralCenters` skips
  unassigned centers, the Morgan generator defaults to radius 3, and a Kekulé SMARTS misses aromatic rings.
- **loud** (3): invalid SMILES in a list (`None` plus a log line).
- **none** (22): straightforward if you know the API.

Prompts never name library functions, so the same text works in every condition.
`tests/test_tasks_solvable.py` solves every task with chemtools and checks that the silent traps are real.

## Metrics logged per episode

Success, status (answered / max_turns / refusal / …), turns, code runs, code errors and their types,
docs searches, introspection (`__doc__`, `dir()`), blocked imports, tokens, cost, wall time.
Full transcripts are in `results/transcripts/`.

## Known limitations (put these in the report)

- **Obfuscation is renaming, not a different library.** The semantics, argument order and return
  types are still RDKit's, and a model may recognize the patterns. It covers 51 functions and 17
  classes; familiar-RDKit agents can still use the rest of RDKit. The docs index is the same 128
  entries in both forms, so documentation content is held constant.
- **Docstrings stay reachable.** `help()` is disabled in every condition, but `__doc__` can't be
  removed from RDKit's C++ functions, so `__doc__` is available everywhere. Its use is logged
  (`introspection:dunder_doc`) so you can report it.
- **The sandbox is not a security boundary.** It limits CPU, starts with an environment without API
  keys, runs in a temp dir and blocks some imports. Model-written code still runs on your machine, so
  use a container if that matters.
- **Ceiling effects.** The models solve most single-step tasks under every condition, so success
  differences are small. The analysis therefore also reports efficiency (turns, code errors, cost)
  and the hard tier on its own.
- **Small samples.** 42 tasks with 3 reps per cell. CIs resample tasks. Report effect sizes with
  intervals rather than p-values.
