"""Provider-neutral model interface.

A client creates a Conversation; the agent loop calls step() to get the next
assistant turn and add_tool_results() to answer its tool calls. Each provider
keeps its own native message history, so provider details (thinking blocks,
tool-call ids) are replayed exactly.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Protocol


@dataclass
class ToolSpec:
    name: str
    description: str
    parameters: dict  # JSON schema for the input object


@dataclass
class ToolCall:
    id: str
    name: str
    args: dict


@dataclass
class Usage:
    input_tokens: int = 0          # uncached input
    output_tokens: int = 0         # includes thinking tokens
    cache_write_tokens: int = 0
    cache_read_tokens: int = 0

    def __add__(self, o: "Usage") -> "Usage":
        return Usage(self.input_tokens + o.input_tokens, self.output_tokens + o.output_tokens,
                     self.cache_write_tokens + o.cache_write_tokens, self.cache_read_tokens + o.cache_read_tokens)


@dataclass
class ToolResult:
    call_id: str
    content: str
    is_error: bool = False


@dataclass
class Turn:
    text: str
    tool_calls: list[ToolCall]
    stop_reason: str               # end_turn | tool_use | max_tokens | refusal | ...
    usage: Usage
    raw: Any = field(default=None, repr=False)  # provider response, for transcripts


class Conversation(Protocol):
    def step(self) -> Turn: ...
    def add_tool_results(self, results: list[ToolResult]) -> None: ...
    def add_user_text(self, text: str) -> None: ...


class ModelClient(Protocol):
    name: str          # short name used in results, e.g. "haiku"
    model_id: str
    max_tokens: int

    def new_conversation(self, system: str, tools: list[ToolSpec], user: str) -> Conversation: ...
