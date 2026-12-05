"""One episode = one model solving one task under one condition."""
from __future__ import annotations

import time
from dataclasses import asdict, dataclass, field

from .budget import Budget, BudgetExceeded, Price
from .docs import index_for
from .grading import grade
from .models.base import ModelClient, ToolResult, ToolSpec, Usage
from .obfuscation import (CHEMTOOLS_CARD_FAMILIAR, CHEMTOOLS_CARD_OBF, RDKIT_CARD_FAMILIAR,
                          RDKIT_CARD_OBF)
from .sandbox.executor import Sandbox
from .tasks import Task

# Interface conditions from the design: library x docs tool.
CONDITIONS = {
    "A": {"library": "rdkit", "docs": False},
    "B": {"library": "rdkit", "docs": True},
    "C": {"library": "chemtools", "docs": False},
    "D": {"library": "chemtools", "docs": True},
}
CARDS = {("rdkit", False): RDKIT_CARD_FAMILIAR, ("rdkit", True): RDKIT_CARD_OBF,
         ("chemtools", False): CHEMTOOLS_CARD_FAMILIAR, ("chemtools", True): CHEMTOOLS_CARD_OBF}

RUN_PYTHON = ToolSpec(
    "run_python",
    "Execute Python code in a persistent session (variables survive between calls). Returns everything "
    "printed to stdout/stderr and any error traceback. The value of a final bare expression is printed.",
    {"type": "object", "properties": {"code": {"type": "string", "description": "Python source code"}},
     "required": ["code"], "additionalProperties": False})
SEARCH_DOCS = ToolSpec(
    "search_docs",
    "Search the chemistry library's documentation. Returns the best matching entries with signatures and "
    "docstrings. Query with words describing what you need, or with a function name.",
    {"type": "object", "properties": {"query": {"type": "string"}},
     "required": ["query"], "additionalProperties": False})
SUBMIT = ToolSpec(
    "submit_answer",
    "Submit the final answer. Call this exactly once, when you are confident. This ends the task.",
    {"type": "object", "properties": {"answer": {"type": "string", "description": "The final answer only"}},
     "required": ["answer"], "additionalProperties": False})

SYSTEM_TEMPLATE = """You are a computational chemistry assistant. Solve the user's task by writing and running Python code with the run_python tool. Do not compute chemistry by hand: use the library.

{card}
This is the only chemistry library available; do not try to import other cheminformatics packages.
{docs_line}

Verify your result before answering. When done, call submit_answer with only the final answer in the requested format."""

DOCS_ON = "You can look up the library's documentation with the search_docs tool. help() is disabled."
DOCS_OFF = "There is no documentation tool, and help() is disabled."
NUDGE = "Please continue using the tools. When you have the final answer, call submit_answer."


@dataclass
class EpisodeResult:
    model: str
    condition: str
    familiarity: str
    library: str
    docs: bool
    task_id: str
    rep: int
    failure_mode: str
    category: str
    status: str = "no_answer"      # answered | no_answer | max_turns | refusal | budget | error
    answer: str | None = None
    correct: bool = False
    parse_error: str | None = None
    n_turns: int = 0
    n_code_runs: int = 0
    n_code_errors: int = 0
    error_types: list[str] = field(default_factory=list)
    n_doc_searches: int = 0
    events: list[str] = field(default_factory=list)
    usage: dict = field(default_factory=dict)
    cost_usd: float = 0.0
    wall_s: float = 0.0
    error: str | None = None


def build_system(library: str, obfuscated: bool, docs: bool) -> str:
    return SYSTEM_TEMPLATE.format(card=CARDS[(library, obfuscated)], docs_line=DOCS_ON if docs else DOCS_OFF)


def build_user(task: Task) -> str:
    return f"{task.prompt}\n\nAnswer format: {task.answer_format}."


def run_episode(client: ModelClient, price: Price, budget: Budget, task: Task, truth, condition: str,
                familiarity: str, rep: int, max_turns: int = 12, exec_timeout_s: float = 30,
                max_output_chars: int = 3000, docs_top_k: int = 3) -> tuple[EpisodeResult, list[dict]]:
    cond = CONDITIONS[condition]
    obfuscated = familiarity == "obfuscated"
    res = EpisodeResult(client.name, condition, familiarity, cond["library"], cond["docs"], task.id, rep,
                        task.failure_mode, task.category)
    transcript: list[dict] = []
    tools = [RUN_PYTHON] + ([SEARCH_DOCS] if cond["docs"] else []) + [SUBMIT]
    system, user = build_system(cond["library"], obfuscated, cond["docs"]), build_user(task)
    transcript.append({"system": system, "user": user})
    total = Usage()
    t0 = time.time()
    nudged = False
    last_input = 3000
    try:
        with Sandbox(cond["library"], obfuscated, exec_timeout_s, max_output_chars) as sb:
            conv = client.new_conversation(system, tools, user)
            for _ in range(max_turns):
                worst = (last_input * 1.5 + 2000) * price.input / 1e6 + client.max_tokens * price.output / 1e6
                budget.reserve(worst)
                try:
                    turn = conv.step()
                except BaseException:
                    budget.release(worst)
                    raise
                cost = price.cost(turn.usage)
                budget.commit(client.name, worst, cost)
                total = total + turn.usage
                last_input = turn.usage.input_tokens + turn.usage.cache_read_tokens + turn.usage.cache_write_tokens
                res.n_turns += 1
                transcript.append({"assistant": turn.text, "tool_calls": [asdict(c) for c in turn.tool_calls],
                                   "stop_reason": turn.stop_reason, "usage": asdict(turn.usage)})
                if turn.stop_reason == "refusal":
                    res.status = "refusal"
                    break
                if not turn.tool_calls:
                    if nudged:
                        break
                    nudged = True
                    conv.add_user_text(NUDGE)
                    continue
                results, submitted = [], False
                for call in turn.tool_calls:
                    if call.name == "submit_answer" and not submitted:
                        res.answer = str(call.args.get("answer", ""))
                        res.status = "answered"
                        submitted = True
                        results.append(ToolResult(call.id, "Answer received."))
                    elif call.name == "run_python":
                        r = sb.run(str(call.args.get("code", "")))
                        res.n_code_runs += 1
                        res.events.extend(r.events)
                        if r.error_type:
                            res.n_code_errors += 1
                            res.error_types.append(r.error_type)
                        results.append(ToolResult(call.id, r.output, bool(r.error_type)))
                    elif call.name == "search_docs" and cond["docs"]:
                        res.n_doc_searches += 1
                        out = index_for(cond["library"], obfuscated).render(str(call.args.get("query", "")), docs_top_k)
                        results.append(ToolResult(call.id, out))
                    else:
                        results.append(ToolResult(call.id, f"Unknown tool {call.name!r}.", True))
                transcript.append({"tool_results": [asdict(r) for r in results]})
                if submitted:
                    break
                conv.add_tool_results(results)
            else:
                res.status = "max_turns"
    except BudgetExceeded as exc:
        res.status, res.error = "budget", str(exc)
    except Exception as exc:  # API errors after SDK retries, crashes: record, don't kill the run
        res.status, res.error = "error", f"{type(exc).__name__}: {exc}"
    res.wall_s = round(time.time() - t0, 2)
    res.usage = asdict(total)
    res.cost_usd = price.cost(total)
    if res.status == "answered":
        g = grade(task, res.answer, truth)
        res.correct, res.parse_error = g["correct"], g["parse_error"]
    return res, transcript
