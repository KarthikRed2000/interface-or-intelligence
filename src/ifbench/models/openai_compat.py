"""OpenAI models, or local open models through an OpenAI-compatible endpoint.

OpenAI:  base_url = https://api.openai.com/v1, api_key_env = "OPENAI_API_KEY"
         (the key is read from that environment variable; never put it in a file)
vLLM:    vllm serve Qwen/Qwen3-8B --enable-auto-tool-choice --tool-call-parser hermes
         base_url = http://localhost:8000/v1
Ollama:  ollama serve; ollama pull qwen3:8b
         base_url = http://localhost:11434/v1
The model must support tool calling.
"""
from __future__ import annotations

import json
import os

from .base import ToolCall, ToolResult, ToolSpec, Turn, Usage


class OpenAICompatClient:
    def __init__(self, name: str, model_id: str, base_url: str, api_key_env: str | None = None,
                 max_tokens: int = 4096, token_param: str = "max_tokens",
                 reasoning_effort: str | None = None, temperature: float | None = None):
        from openai import OpenAI

        self.name = name
        self.model_id = model_id
        self.max_tokens = max_tokens
        self.token_param = token_param          # OpenAI reasoning models need "max_completion_tokens"
        self.reasoning_effort = reasoning_effort
        self.temperature = temperature
        if api_key_env:
            api_key = os.environ.get(api_key_env)
            if not api_key:
                raise RuntimeError(f"model {name!r} needs the environment variable {api_key_env}")
        else:
            api_key = "not-needed"               # local servers ignore the key
        self._client = OpenAI(base_url=base_url, api_key=api_key, max_retries=4)

    def new_conversation(self, system: str, tools: list[ToolSpec], user: str) -> "OpenAICompatConversation":
        return OpenAICompatConversation(self, system, tools, user)


class OpenAICompatConversation:
    def __init__(self, client: OpenAICompatClient, system: str, tools: list[ToolSpec], user: str):
        self.c = client
        self.tools = [{"type": "function", "function": {"name": t.name, "description": t.description,
                                                        "parameters": t.parameters}} for t in tools]
        self.messages: list[dict] = [{"role": "system", "content": system}, {"role": "user", "content": user}]

    def step(self) -> Turn:
        kwargs = {"model": self.c.model_id, "messages": self.messages, "tools": self.tools,
                  self.c.token_param: self.c.max_tokens}
        if self.c.reasoning_effort:
            kwargs["reasoning_effort"] = self.c.reasoning_effort
        if self.c.temperature is not None:
            kwargs["temperature"] = self.c.temperature
        resp = self.c._client.chat.completions.create(**kwargs)
        msg = resp.choices[0].message
        calls = []
        for tc in msg.tool_calls or []:
            try:
                args = json.loads(tc.function.arguments or "{}")
            except json.JSONDecodeError:
                args = {"__invalid_json__": tc.function.arguments}
            calls.append(ToolCall(tc.id, tc.function.name, args))
        entry = {"role": "assistant", "content": msg.content or ""}
        if msg.tool_calls:
            entry["tool_calls"] = [{"id": tc.id, "type": "function",
                                    "function": {"name": tc.function.name, "arguments": tc.function.arguments}}
                                   for tc in msg.tool_calls]
        self.messages.append(entry)
        u = resp.usage
        prompt = getattr(u, "prompt_tokens", 0) or 0
        details = getattr(u, "prompt_tokens_details", None)
        cached = (getattr(details, "cached_tokens", 0) or 0) if details else 0
        # Cached prompt tokens are billed at the cached rate; reasoning tokens are part of completion_tokens.
        usage = Usage(input_tokens=prompt - cached, output_tokens=getattr(u, "completion_tokens", 0) or 0,
                      cache_read_tokens=cached)
        finish = resp.choices[0].finish_reason or ""
        stop = {"tool_calls": "tool_use", "stop": "end_turn", "length": "max_tokens",
                "content_filter": "refusal"}.get(finish, finish)
        return Turn(msg.content or "", calls, stop, usage, resp)

    def add_tool_results(self, results: list[ToolResult]) -> None:
        for r in results:
            content = r.content if not r.is_error else f"[error]\n{r.content}"
            self.messages.append({"role": "tool", "tool_call_id": r.call_id, "content": content})

    def add_user_text(self, text: str) -> None:
        self.messages.append({"role": "user", "content": text})
