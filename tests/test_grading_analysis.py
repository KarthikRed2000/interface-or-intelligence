import json
import random

import pytest

from ifbench.analysis import hypotheses, load
from ifbench.grading import parse_answer
from ifbench.tasks import TASKS


@pytest.mark.parametrize("raw,grader,expected", [
    ("206.29", "float", 206.29), ("MW is 206.29 g/mol", "float", 206.29), ("33", "int", 33),
    ("33.0", "int", 33), ("True", "bool", True), ("no", "bool", False), ("[2, 3, 5]", "int_list", [2, 3, 5]),
    ("2, 3 and 5", "int_list", [2, 3, 5]), ('["R", "S"]', "str_list", ["R", "S"]), ("R, S", "str_list", ["R", "S"]),
    ("`CCO`", "smiles", "CCO"),
])
def test_parse_answer(raw, grader, expected):
    assert parse_answer(raw, grader) == expected


def test_ambiguous_number_is_rejected():
    with pytest.raises(ValueError):
        parse_answer("between 1 and 2", "float")


def test_analysis_recovers_planted_effects(tmp_path):
    """Haiku A = 40%, haiku D = 80%, sonnet A = 60%: interface +40 pp, model +20 pp."""
    rate = {("haiku", "A"): .4, ("haiku", "B"): .5, ("haiku", "C"): .7, ("haiku", "D"): .8,
            ("sonnet", "A"): .6, ("sonnet", "D"): .85}
    rng = random.Random(0)
    rows = []
    for (m, c), p in rate.items():
        for fam in ("familiar", "obfuscated"):
            for t in TASKS:
                for rep in range(20):
                    rows.append({"model": m, "condition": c, "familiarity": fam, "task_id": t.id, "rep": rep,
                                 "status": "answered", "correct": rng.random() < p, "failure_mode": t.failure_mode,
                                 "n_turns": 3, "n_code_errors": 0, "n_doc_searches": 0, "cost_usd": 0.0,
                                 "usage": {"output_tokens": 0}})
    f = tmp_path / "ep.jsonl"
    f.write_text("\n".join(json.dumps(r) for r in rows))
    h = hypotheses(load(f), n_boot=200).set_index("contrast")
    assert h.loc["interface effect: haiku D - A [pooled]", "effect_pp"] == pytest.approx(40, abs=5)
    assert h.loc["model effect: sonnet A - haiku A [pooled]", "effect_pp"] == pytest.approx(20, abs=5)
    row = h.loc["interface - model: haiku D - sonnet A [pooled]"]
    assert row["ci_lo"] > 0


def test_ladder_recovers_planted_tiers(tmp_path):
    """Three-rung ladder: w D (80%) beats m A (50%) and ties s A (80%)."""
    from ifbench.analysis import ladder_order, ladder_table, main, outcome_table, tier_equivalence
    rate = {"w": {"A": .2, "B": .3, "C": .6, "D": .8}, "m": {"A": .5, "B": .55, "C": .8, "D": .9},
            "s": {"A": .8, "B": .8, "C": .9, "D": .95}}
    rng = random.Random(1)
    rows = []
    for m, conds in rate.items():
        for c, p in conds.items():
            for fam in ("familiar", "obfuscated"):
                for t in TASKS:
                    for rep in range(20):
                        ok = rng.random() < p
                        rows.append({"model": m, "condition": c, "familiarity": fam, "task_id": t.id, "rep": rep,
                                     "status": "answered" if ok or rep % 2 else "max_turns", "correct": ok,
                                     "failure_mode": t.failure_mode, "category": t.category, "n_turns": 3,
                                     "n_code_errors": 0, "n_doc_searches": 0, "cost_usd": 0.001,
                                     "usage": {"output_tokens": 0}, "events": []})
    f = tmp_path / "ep.jsonl"
    f.write_text("\n".join(json.dumps(r) for r in rows))
    df = load(f)
    assert ladder_order(df) == ["w", "m", "s"]
    lad = ladder_table(df, ["w", "m", "s"], n_boot=200).set_index(["model", "familiarity"])
    assert lad.loc[("w", "familiar"), "interface D-A"] == pytest.approx(60, abs=5)
    teq = tier_equivalence(df, ["w", "m", "s"], n_boot=200).set_index(["weak", "strong", "familiarity"])
    assert teq.loc[("w", "m", "familiar"), "verdict"] == "interface better"
    assert teq.loc[("w", "s", "familiar"), "verdict"] == "about equal"
    oc = outcome_table(df)
    assert ((oc["correct"] + oc["wrong_answer"] + oc["out_of_turns"] + oc["no_answer"]) - 1).abs().max() < 1e-9
    main(f, tmp_path / "out", n_boot=50, weak="w", strong="s")
    assert (tmp_path / "out" / "ladder.png").exists() and (tmp_path / "out" / "frontier.png").exists()
