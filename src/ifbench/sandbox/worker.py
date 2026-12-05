"""Sandbox worker: a persistent Python namespace driven over JSON lines on stdin/stdout.

Started by ifbench.sandbox.executor.Sandbox. One worker serves one episode.
argv[1] is a JSON condition: {"library": "rdkit"|"chemtools", "obfuscated": bool}.

Not a security boundary. It limits memory and CPU, runs in a temp dir, and gets an
environment without API keys. Run the whole benchmark in a container if you need
real isolation.
"""
from __future__ import annotations

import ast
import builtins
import contextlib
import io
import json
import os
import sys
import traceback

AGENT_FILE = "<agent>"
REAL_LIBS = {"rdkit": "rdkit", "chemtools": "chemtools"}
ALWAYS_BLOCKED = {"subprocess", "socket", "urllib", "http", "requests", "httpx", "anthropic", "openai",
                  "ifbench", "pydoc", "inspect", "importlib", "ctypes", "multiprocessing"}


class BlockedImport(ModuleNotFoundError):
    """Raised for imports the condition forbids. Its message is never sanitized."""


def _quotes_agent_text(exc: BaseException) -> bool:
    """NameError, or AttributeError raised directly by an agent-code expression."""
    if isinstance(exc, NameError) and not isinstance(exc, AttributeError):
        return True
    if type(exc) is AttributeError:
        tb = exc.__traceback__
        while tb is not None and tb.tb_next is not None:
            tb = tb.tb_next
        return tb is not None and tb.tb_frame.f_code.co_filename == AGENT_FILE
    return False


def _setup(cond: dict):
    from rdkit import rdBase

    rdBase.LogToPythonStderr()  # RDKit C++ warnings/errors become capturable text

    obf = None
    allowed = REAL_LIBS[cond["library"]]
    blocked = set(ALWAYS_BLOCKED) | (set(REAL_LIBS.values()) - {allowed})
    if cond["obfuscated"]:
        from ifbench.obfuscation import for_library

        obf = for_library(cond["library"])
        obf.install()
        blocked.add(allowed)  # the real library is hidden; only the renamed one exists
    return obf, blocked


def main() -> None:
    cond = json.loads(sys.argv[1])
    obf, blocked = _setup(cond)
    ns: dict = {"__name__": "__main__", "__builtins__": builtins}
    real_import = builtins.__import__
    events: list[str] = []

    def guarded_import(name, globals=None, locals=None, fromlist=(), level=0):
        if globals is ns and level == 0 and name.split(".")[0] in blocked:
            events.append(f"blocked_import:{name}")
            raise BlockedImport(f"No module named '{name.split('.')[0]}'")
        return real_import(name, globals, locals, fromlist, level)

    def no_help(*_a, **_k):
        events.append("help_call")
        print("help() is not available in this environment.")

    builtins.__import__ = guarded_import
    builtins.help = no_help
    sanitize = obf.sanitize if obf else (lambda s: s)

    # Private protocol channel: agent code that writes to fd 1 or sys.__stdout__
    # cannot corrupt the JSON stream, because fd 1 now points at stderr.
    out_stream = os.fdopen(os.dup(1), "w")
    os.dup2(2, 1)
    sys.stdout = sys.__stdout__ = os.fdopen(1, "w", closefd=False)
    for line in sys.stdin:
        req = json.loads(line)
        events.clear()
        buf = io.StringIO()
        error_type = None
        error_text = ""
        try:
            tree = ast.parse(req["code"], filename=AGENT_FILE)
            last_expr = None
            if tree.body and isinstance(tree.body[-1], ast.Expr):
                last_expr = ast.Expression(tree.body.pop().value)
            with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
                exec(compile(tree, AGENT_FILE, "exec"), ns)
                if last_expr is not None:
                    value = eval(compile(last_expr, AGENT_FILE, "eval"), ns)
                    if value is not None:
                        print(repr(value))
        except BaseException as exc:  # report everything, including SystemExit
            tb = [f for f in traceback.extract_tb(exc.__traceback__) if f.filename == AGENT_FILE]
            text = "Traceback (most recent call last):\n" if tb else ""
            text += "".join(traceback.format_list(tb))
            if isinstance(exc, BlockedImport):
                error_type = "ModuleNotFoundError"
                error_text = sanitize(text) + f"ModuleNotFoundError: {exc}\n"
            elif getattr(exc, "_ifb_raw", False) or _quotes_agent_text(exc):
                # The message quotes a name the agent typed; rewriting it would lie.
                base = type(exc).__name__ if not getattr(exc, "_ifb_raw", False) else type(exc).__mro__[1].__name__
                error_type = base
                error_text = sanitize(text) + f"{base}: {exc}\n"
            else:
                error_type = sanitize(type(exc).__name__)
                error_text = sanitize(text + "".join(traceback.format_exception_only(type(exc), exc)))
        out = sanitize(buf.getvalue()) + error_text
        out_stream.write(json.dumps({"output": out, "error_type": error_type, "events": list(events)}) + "\n")
        out_stream.flush()


if __name__ == "__main__":
    main()
