"""Lenient parsing, strict comparison. The agent submits its answer as a string."""
from __future__ import annotations

import json
import math
import re
from typing import Any

from rdkit import Chem, RDLogger

from .tasks import Task

RDLogger.DisableLog("rdApp.*")
_NUM = re.compile(r"[-+]?(?:\d+\.\d*|\.\d+|\d+)(?:[eE][-+]?\d+)?")


def _json_or_none(s: str):
    try:
        return json.loads(s)
    except (ValueError, TypeError):
        return None


def parse_answer(raw: str, grader: str) -> Any:
    """Turn the submitted string into a typed value. Raises ValueError if impossible."""
    s = str(raw).strip().strip("`").strip()
    if grader in ("float", "int"):
        nums = _NUM.findall(s)
        if len(nums) != 1:
            raise ValueError(f"expected exactly one number, found {len(nums)}")
        x = float(nums[0])
        if grader == "int":
            if not x.is_integer():
                raise ValueError("expected an integer")
            return int(x)
        return x
    if grader == "bool":
        low = s.lower().strip(".")
        if low in ("true", "yes", "1"):
            return True
        if low in ("false", "no", "0"):
            return False
        raise ValueError("expected true or false")
    if grader in ("int_list", "int_list_ordered"):
        v = _json_or_none(s)
        if isinstance(v, list) and all(isinstance(i, int) for i in v):
            return v
        return [int(n) for n in re.findall(r"-?\d+", s)]
    if grader == "str_list":
        v = _json_or_none(s)
        if isinstance(v, list):
            return [str(i).strip() for i in v]
        return [p.strip().strip("'\"") for p in re.split(r"[,\s]+", s.strip("[]")) if p.strip()]
    if grader in ("str", "smiles"):
        v = _json_or_none(s)
        return (v if isinstance(v, str) else s).strip().strip("'\"")
    raise ValueError(f"unknown grader {grader}")


def _canon(smiles: str) -> str | None:
    m = Chem.MolFromSmiles(smiles)
    return Chem.MolToSmiles(m) if m is not None else None


def grade(task: Task, raw_answer: str | None, truth: Any) -> dict:
    """Return {"correct": bool, "parsed": value, "parse_error": str|None}."""
    if raw_answer is None:
        return {"correct": False, "parsed": None, "parse_error": "no answer submitted"}
    try:
        v = parse_answer(raw_answer, task.grader)
    except ValueError as exc:
        return {"correct": False, "parsed": None, "parse_error": str(exc)}
    g = task.grader
    if g == "float":
        ok = math.isclose(v, float(truth), abs_tol=task.abs_tol, rel_tol=task.rel_tol)
    elif g == "smiles":
        c = _canon(v)
        ok = c is not None and c == _canon(truth)
    elif g == "int_list":
        ok = sorted(v) == sorted(truth)
    elif g == "int_list_ordered":
        ok = list(v) == list(truth)
    else:
        ok = v == truth
    return {"correct": bool(ok), "parsed": v, "parse_error": None}
