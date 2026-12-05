"""A free scripted client for testing the pipeline end to end (no API calls)."""
from __future__ import annotations

import itertools

from .base import ToolCall, ToolResult, ToolSpec, Turn, Usage

_IMPORTS = {"rdkit": "from rdkit import Chem", "molkit": "import molkit",
            "chemtools": "import chemtools", "labkit": "import labkit"}


class MockClient:
    """Runs one import, one docs search (if offered), then submits '0'."""

    def __init__(self, name: str = "mock", model_id: str = "mock", max_tokens: int = 1000):
        self.name, self.model_id, self.max_tokens = name, model_id, max_tokens

    def new_conversation(self, system: str, tools: list[ToolSpec], user: str) -> "MockConversation":
        return MockConversation(system, [t.name for t in tools])


class MockConversation:
    def __init__(self, system: str, tool_names: list[str]):
        lib = next((k for k in _IMPORTS if f"import {k}" in system), "rdkit")
        script = [ToolCall("c1", "run_python", {"code": f"{_IMPORTS[lib]}\nprint('ok')"})]
        if "search_docs" in tool_names:
            script.append(ToolCall("c2", "search_docs", {"query": "molecular weight"}))
        script.append(ToolCall("c3", "submit_answer", {"answer": "0"}))
        self._script = iter(script)
        self._ids = itertools.count()
        self.results: list[ToolResult] = []

    def step(self) -> Turn:
        call = next(self._script, None)
        if call is None:
            return Turn("done", [], "end_turn", Usage(100, 10))
        return Turn("", [call], "tool_use", Usage(100, 20))

    def add_tool_results(self, results: list[ToolResult]) -> None:
        self.results.extend(results)

    def add_user_text(self, text: str) -> None:
        pass
