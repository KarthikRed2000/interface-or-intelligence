"""OpenAI models through the Responses API (needed for function tools + reasoning on GPT-6).

Stateless: store=False, and the encrypted reasoning items are requested and replayed
each turn, so the model keeps its reasoning across tool calls without OpenAI keeping
the conversation. The key is read from an environment variable (or the project .env).
"""
from __future__ import annotations

import json
import os

from .base import ToolCall, ToolResult, ToolSpec, Turn, Usage


class OpenAIResponsesClient:
    def __init__(self, name: str, model_id: str, api_key_env: str = "OPENAI_API_KEY",
                 base_url: str | None = None, max_tokens: int = 8000, reasoning_effort: str | None = None,
                 token_param: str | None = None):
        from openai import OpenAI

        self.name = name
        self.model_id = model_id
        self.max_tokens = max_tokens
        self.reasoning_effort = reasoning_effort
        api_key = os.environ.get(api_key_env)
        if not api_key:
            raise RuntimeError(f"model {name!r} needs the environment variable {api_key_env} (or a .env entry)")
        kw = {"api_key": api_key, "max_retries": 4}
        if base_url:
            kw["base_url"] = base_url
        self._client = OpenAI(**kw)

    def new_conversation(self, system: str, tools: list[ToolSpec], user: str) -> "OpenAIResponsesConversation":
        return OpenAIResponsesConversation(self, system, tools, user)


class OpenAIResponsesConversation:
    def __init__(self, client: OpenAIResponsesClient, system: str, tools: list[ToolSpec], user: str):
        self.c = client
        self.system = system
        self.tools = [{"type": "function", "name": t.name, "description": t.description,
                       "parameters": t.parameters, "strict": True} for t in tools]
        self.input: list = [{"role": "user", "content": user}]

    def step(self) -> Turn:
        kwargs = dict(model=self.c.model_id, instructions=self.system, input=self.input, tools=self.tools,
                      max_output_tokens=self.c.max_tokens, store=False,
                      include=["reasoning.encrypted_content"])
        if self.c.reasoning_effort:
            kwargs["reasoning"] = {"effort": self.c.reasoning_effort}
        resp = self.c._client.responses.create(**kwargs)
        calls, texts = [], []
        for item in resp.output:
            # Replay every output item (reasoning, message, function_call) unchanged next turn.
            self.input.append(item.model_dump(mode="json", by_alias=True, exclude_none=True))
            if item.type == "function_call":
                try:
                    args = json.loads(item.arguments or "{}")
                except json.JSONDecodeError:
                    args = {"__invalid_json__": item.arguments}
                calls.append(ToolCall(item.call_id, item.name, args))
            elif item.type == "message":
                for part in item.content or []:
                    if getattr(part, "type", "") == "output_text":
                        texts.append(part.text)
                    elif getattr(part, "type", "") == "refusal":
                        texts.append(part.refusal)
        u = resp.usage
        cached = 0
        if u is not None and u.input_tokens_details is not None:
            cached = u.input_tokens_details.cached_tokens or 0
        usage = Usage(input_tokens=(u.input_tokens if u else 0) - cached,
                      output_tokens=u.output_tokens if u else 0,  # includes reasoning tokens
                      cache_read_tokens=cached)
        if any(getattr(p, "type", "") == "refusal" for i in resp.output if i.type == "message" for p in i.content or []):
            stop = "refusal"
        elif resp.status == "incomplete":
            reason = getattr(resp.incomplete_details, "reason", "") or ""
            stop = "refusal" if reason == "content_filter" else "max_tokens"
        else:
            stop = "tool_use" if calls else "end_turn"
        return Turn("".join(texts), calls, stop, usage, resp)

    def add_tool_results(self, results: list[ToolResult]) -> None:
        for r in results:
            out = r.content if not r.is_error else f"[error]\n{r.content}"
            self.input.append({"type": "function_call_output", "call_id": r.call_id, "output": out})

    def add_user_text(self, text: str) -> None:
        self.input.append({"role": "user", "content": text})
