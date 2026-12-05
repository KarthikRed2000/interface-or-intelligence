"""Hard USD budget shared by every run, persisted so it survives restarts.

Before each API call, `reserve` checks that the worst case for that call
(input at the uncached rate + max_tokens of output) still fits under the cap.
After the call, `commit` books the actual cost from the usage numbers.
"""
from __future__ import annotations

import json
import threading
from dataclasses import dataclass
from pathlib import Path

from .models.base import Usage


class BudgetExceeded(RuntimeError):
    pass


@dataclass(frozen=True)
class Price:
    input: float
    output: float
    cache_write: float
    cache_read: float

    def cost(self, u: Usage) -> float:
        return (u.input_tokens * self.input + u.output_tokens * self.output
                + u.cache_write_tokens * self.cache_write + u.cache_read_tokens * self.cache_read) / 1e6


class Budget:
    def __init__(self, cap_usd: float, ledger: Path):
        self.cap = cap_usd
        self.ledger = Path(ledger)
        self._lock = threading.Lock()
        self._reserved = 0.0
        data = json.loads(self.ledger.read_text()) if self.ledger.exists() else {}
        self.spent = float(data.get("spent_usd", 0.0))
        self.by_model: dict[str, float] = data.get("by_model", {})

    def reserve(self, worst_case_usd: float) -> None:
        with self._lock:
            if self.spent + self._reserved + worst_case_usd > self.cap:
                raise BudgetExceeded(
                    f"budget cap ${self.cap:.2f} reached (spent ${self.spent:.4f}, "
                    f"in flight ${self._reserved:.4f}, next call up to ${worst_case_usd:.4f})")
            self._reserved += worst_case_usd

    def commit(self, model: str, worst_case_usd: float, actual_usd: float) -> None:
        with self._lock:
            self._reserved -= worst_case_usd
            self.spent += actual_usd
            self.by_model[model] = self.by_model.get(model, 0.0) + actual_usd
            self.ledger.parent.mkdir(parents=True, exist_ok=True)
            tmp = self.ledger.with_suffix(".tmp")
            tmp.write_text(json.dumps({"cap_usd": self.cap, "spent_usd": self.spent, "by_model": self.by_model}, indent=2))
            tmp.replace(self.ledger)

    def release(self, worst_case_usd: float) -> None:
        with self._lock:
            self._reserved -= worst_case_usd

    @property
    def remaining(self) -> float:
        return self.cap - self.spent
