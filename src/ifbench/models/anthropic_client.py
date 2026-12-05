"""Claude via the official Anthropic SDK (manual tool-use loop, prompt caching on)."""
from __future__ import annotations

import anthropic

from .base import ToolCall, ToolResult, ToolSpec, Turn, Usage


class AnthropicClient:
    def __init__(self, name: str, model_id: str, max_tokens: int = 8000, effort: str | None = "medium"):
        self.name = name
        self.model_id = model_id
        self.max_tokens = max_tokens
        self.effort = effort
        # Retries for 429/5xx are built into the SDK.
        self._client = anthropic.Anthropic(max_retries=4)

    def new_conversation(self, system: str, tools: list[ToolSpec], user: str) -> "AnthropicConversation":
        return AnthropicConversation(self, system, tools, user)


class AnthropicConversation:
    def __init__(self, client: AnthropicClient, system: str, tools: list[ToolSpec], user: str):
        self.c = client
        self.system = system
        self.tools = [{"name": t.name, "description": t.description, "input_schema": t.parameters,
                       "strict": True} for t in tools]
        self.messages: list[dict] = [{"role": "user", "content": user}]

    def step(self) -> Turn:
        kwargs = dict(
            model=self.c.model_id,
            max_tokens=self.c.max_tokens,
            system=self.system,
            tools=self.tools,
            messages=self.messages,
            # Automatic caching: the growing conversation prefix is re-read at the cache rate.
            cache_control={"type": "ephemeral"},
        )
        if self.c.effort:
            kwargs["output_config"] = {"effort": self.c.effort}
        resp = self.c._client.messages.create(**kwargs)
        # Append the full content (thinking blocks included) unchanged, as the API requires.
        self.messages.append({"role": "assistant", "content": resp.content})
        text = "".join(b.text for b in resp.content if b.type == "text")
        calls = [ToolCall(b.id, b.name, dict(b.input)) for b in resp.content if b.type == "tool_use"]
        u = resp.usage
        usage = Usage(u.input_tokens, u.output_tokens,
                      getattr(u, "cache_creation_input_tokens", 0) or 0,
                      getattr(u, "cache_read_input_tokens", 0) or 0)
        return Turn(text, calls, resp.stop_reason or "", usage, resp)

    def add_tool_results(self, results: list[ToolResult]) -> None:
        # All results for one assistant turn go back in a single user message.
        self.messages.append({"role": "user", "content": [
            {"type": "tool_result", "tool_use_id": r.call_id, "content": r.content, "is_error": r.is_error}
            for r in results]})

    def add_user_text(self, text: str) -> None:
        self.messages.append({"role": "user", "content": text})
