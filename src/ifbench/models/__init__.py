"""Model registry. Add a local model in configs/models.toml (no code changes needed)."""
from __future__ import annotations

import tomllib
from pathlib import Path

from .base import ModelClient, ToolCall, ToolResult, ToolSpec, Turn, Usage

CONFIG = Path(__file__).resolve().parents[3] / "configs" / "models.toml"


def load_model_configs(path: Path = CONFIG) -> dict[str, dict]:
    with open(path, "rb") as f:
        return tomllib.load(f)["models"]


def make_client(name: str, path: Path = CONFIG) -> ModelClient:
    cfg = dict(load_model_configs(path)[name])
    provider = cfg.pop("provider")
    cfg.pop("price", None)
    if provider == "anthropic":
        from .anthropic_client import AnthropicClient
        return AnthropicClient(name, **cfg)
    if provider == "openai_compat":
        from .openai_compat import OpenAICompatClient
        return OpenAICompatClient(name, **cfg)
    if provider == "openai_responses":
        from .openai_responses import OpenAIResponsesClient
        return OpenAIResponsesClient(name, **cfg)
    if provider == "mock":
        from .mock import MockClient
        return MockClient(name, **cfg)
    raise ValueError(f"unknown provider {provider!r}")


__all__ = ["ModelClient", "ToolCall", "ToolResult", "ToolSpec", "Turn", "Usage", "make_client", "load_model_configs"]
