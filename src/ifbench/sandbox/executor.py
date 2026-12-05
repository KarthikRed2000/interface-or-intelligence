"""Host side of the sandbox: start a worker, send code, enforce timeouts, truncate output."""
from __future__ import annotations

import json
import os
import queue
import re
import subprocess
import sys
import tempfile
import threading
from dataclasses import dataclass, field

# Environment variables passed to the worker. API keys are deliberately absent.
_ENV_KEEP = ("PATH", "HOME", "LANG", "LC_ALL", "TMPDIR", "SYSTEMROOT")

INTROSPECTION_PATTERNS = {
    "dunder_doc": re.compile(r"__doc__"),
    "dir_call": re.compile(r"\bdir\("),
    "vars_call": re.compile(r"\bvars\("),
    "sys_modules": re.compile(r"sys\.modules"),
}


@dataclass
class ExecResult:
    output: str
    error_type: str | None
    timed_out: bool = False
    events: list[str] = field(default_factory=list)
    truncated: bool = False


def _limits():  # runs in the child before exec (POSIX only)
    try:
        import resource

        resource.setrlimit(resource.RLIMIT_CPU, (600, 600))
        mem = 4 * 1024**3
        try:
            resource.setrlimit(resource.RLIMIT_AS, (mem, mem))
        except (ValueError, OSError):
            pass  # macOS does not support RLIMIT_AS
    except Exception:
        pass


def truncate(text: str, max_chars: int) -> tuple[str, bool]:
    if len(text) <= max_chars:
        return text, False
    head, tail = max_chars * 2 // 3, max_chars // 3
    cut = len(text) - head - tail
    return f"{text[:head]}\n... [{cut} characters truncated] ...\n{text[-tail:]}", True


class Sandbox:
    """A persistent Python session for one episode. Use as a context manager."""

    def __init__(self, library: str, obfuscated: bool, timeout_s: float = 30.0, max_output_chars: int = 3000):
        self.cond = {"library": library, "obfuscated": obfuscated}
        self.timeout_s = timeout_s
        self.max_output_chars = max_output_chars
        self.proc: subprocess.Popen | None = None
        self._tmp = tempfile.TemporaryDirectory(prefix="ifbench_")
        self.n_restarts = 0

    # ------------------------------------------------------------ lifecycle
    def start(self) -> None:
        env = {k: os.environ[k] for k in _ENV_KEEP if k in os.environ}
        env["PYTHONHASHSEED"] = "0"
        env["PYTHONPATH"] = os.pathsep.join(p for p in sys.path if p)  # find ifbench/chemtools
        self.proc = subprocess.Popen(
            [sys.executable, "-u", "-m", "ifbench.sandbox.worker", json.dumps(self.cond)],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            cwd=self._tmp.name, env=env, text=True, bufsize=1,
            preexec_fn=_limits if os.name == "posix" else None,
        )
        self._q: queue.Queue = queue.Queue()
        threading.Thread(target=self._reader, args=(self.proc, self._q), daemon=True).start()

    @staticmethod
    def _reader(proc, q):
        for line in proc.stdout:
            q.put(line)
        q.put(None)

    def close(self) -> None:
        if self.proc and self.proc.poll() is None:
            self.proc.kill()
            self.proc.wait()
        self.proc = None

    def __enter__(self):
        self.start()
        return self

    def __exit__(self, *exc):
        self.close()
        self._tmp.cleanup()

    # ------------------------------------------------------------ run
    def run(self, code: str) -> ExecResult:
        if self.proc is None or self.proc.poll() is not None:
            self.start()
            self.n_restarts += 1
        events = [f"introspection:{k}" for k, p in INTROSPECTION_PATTERNS.items() if p.search(code)]
        try:
            self.proc.stdin.write(json.dumps({"code": code}) + "\n")
            self.proc.stdin.flush()
            line = self._q.get(timeout=self.timeout_s)
        except queue.Empty:
            self.close()
            return ExecResult(
                f"TimeoutError: execution exceeded {self.timeout_s:.0f} s. The Python session was "
                "restarted; variables from earlier calls are gone.", "Timeout", True, events)
        except (BrokenPipeError, OSError):
            line = None
        if line is None:
            self.close()
            return ExecResult("The Python process crashed (e.g. out of memory or a fatal library error). "
                              "The session was restarted; variables from earlier calls are gone.",
                              "Crash", False, events)
        msg = json.loads(line)
        out, cut = truncate(msg["output"], self.max_output_chars)
        if not out.strip():
            out = "(no output)"
        return ExecResult(out, msg["error_type"], False, events + msg["events"], cut)
