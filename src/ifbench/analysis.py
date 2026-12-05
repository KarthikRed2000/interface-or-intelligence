"""Analysis of results/episodes.jsonl: cell success rates and the three hypotheses.

Every effect is a contrast of success rates between cells, averaged over tasks,
with a 95% bootstrap CI that resamples TASKS (the unit we generalize over;
repetitions of one task are not independent). Effects are in percentage points.

H1  interface effect (haiku D - haiku A)  vs  model effect (sonnet A - haiku A)
H2  interface effect for haiku vs sonnet; and for silent-failure vs other tasks
H3  docs effect (B - A, D - C) on obfuscated vs familiar libraries
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

CELL = ["model", "condition", "familiarity"]


def load(path: Path) -> pd.DataFrame:
    rows = [json.loads(line) for line in Path(path).read_text().splitlines() if line.strip()]
    df = pd.DataFrame(rows)
    # Infrastructure failures are not evidence about the agent.
    df = df[~df["status"].isin(["budget", "error"])].copy()
    df["correct"] = df["correct"].astype(float)
    df["silent"] = df["failure_mode"].eq("silent")
    df["tokens_out"] = df["usage"].map(lambda u: u.get("output_tokens", 0))
    df["hard"] = df["category"].eq("hard") if "category" in df else False
    if "wall_s" not in df:
        df["wall_s"] = np.nan
    return df


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return (math.nan, math.nan)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (c - h, c + h)


def cell_table(df: pd.DataFrame) -> pd.DataFrame:
    g = df.groupby(CELL)
    t = g.agg(n=("correct", "size"), k=("correct", "sum"), turns=("n_turns", "mean"),
              code_errors=("n_code_errors", "mean"), doc_searches=("n_doc_searches", "mean"),
              cost_usd=("cost_usd", "sum"), latency_s=("wall_s", "mean"),
              tokens_out=("tokens_out", "mean")).reset_index()
    t["success"] = t["k"] / t["n"]
    ci = [wilson(int(k), int(n)) for k, n in zip(t["k"], t["n"])]
    t["ci_lo"], t["ci_hi"] = [c[0] for c in ci], [c[1] for c in ci]
    t["cost_per_success"] = t["cost_usd"] / t["k"].replace(0, np.nan)
    return t


# ---------------------------------------------------------------- contrasts

def _task_matrix(df: pd.DataFrame, cells: list[dict], value: str = "correct") -> np.ndarray | None:
    """tasks x cells matrix of per-task success rates (NaN where a task lacks data)."""
    cols = []
    for spec in cells:
        sub = df
        for k, v in spec.items():
            sub = sub[sub[k].isin(v if isinstance(v, (list, tuple)) else [v])]
        cols.append(sub.groupby("task_id")[value].mean())
    if any(c.empty for c in cols):
        return None
    m = pd.concat(cols, axis=1).dropna()
    return m.to_numpy() if len(m) else None


def contrast(df: pd.DataFrame, weights: list[tuple[float, dict]], n_boot: int = 2000, seed: int = 0,
             value: str = "correct", scale: float = 100.0) -> dict:
    """Effect = sum_i w_i * mean(value | cell_i), averaged over tasks present in every cell.
    For value="correct" the result is in percentage points (scale=100)."""
    m = _task_matrix(df, [c for _, c in weights], value)
    if m is None:
        return {"effect_pp": math.nan, "ci_lo": math.nan, "ci_hi": math.nan, "n_tasks": 0}
    w = np.array([w for w, _ in weights])
    per_task = m @ w
    rng = np.random.default_rng(seed)
    boots = [per_task[rng.integers(0, len(per_task), len(per_task))].mean() for _ in range(n_boot)]
    lo, hi = np.percentile(boots, [2.5, 97.5])
    return {"effect_pp": scale * per_task.mean(), "ci_lo": scale * lo, "ci_hi": scale * hi, "n_tasks": len(per_task)}


def hypotheses(df: pd.DataFrame, n_boot: int = 2000, weak: str = "haiku", strong: str = "sonnet") -> pd.DataFrame:
    rows = []
    fams = {"familiar": ["familiar"], "obfuscated": ["obfuscated"], "pooled": ["familiar", "obfuscated"]}
    W, S = weak, strong

    def add(h, name, weights, sub=None):
        r = contrast(df if sub is None else sub, weights, n_boot)
        rows.append({"hypothesis": h, "contrast": name, **r})

    def cell(m, c, f):
        return {"model": m, "condition": c, "familiarity": f}

    for fname, f in fams.items():
        wA, wD, sA, sD = cell(W, "A", f), cell(W, "D", f), cell(S, "A", f), cell(S, "D", f)
        add("H1", f"interface effect: {W} D - A [{fname}]", [(1, wD), (-1, wA)])
        add("H1", f"model effect: {S} A - {W} A [{fname}]", [(1, sA), (-1, wA)])
        add("H1", f"interface - model: {W} D - {S} A [{fname}]", [(1, wD), (-1, sA)])
        add("H2", f"interface effect {S} D - A [{fname}]", [(1, sD), (-1, sA)])
        add("H2", f"weaker-model bonus: ({W} D-A) - ({S} D-A) [{fname}]", [(1, wD), (-1, wA), (-1, sD), (1, sA)])
        for label, mask in (("silent", df["silent"]), ("not silent", ~df["silent"]), ("hard", df["hard"])):
            add("H2", f"{W} D - A on {label} tasks [{fname}]", [(1, wD), (-1, wA)], df[mask])
        add("H1", f"model effect on hard tasks: {S} A - {W} A [{fname}]", [(1, sA), (-1, wA)], df[df["hard"]])
    # Silent-vs-other needs different task sets, so the two effects are compared directly (no CI).
    for fname, f in fams.items():
        eff = {lab: contrast(df[mask], [(1, cell(W, "D", f)), (-1, cell(W, "A", f))], n_boot)
               for lab, mask in (("silent", df["silent"]), ("other", ~df["silent"]))}
        rows.append({"hypothesis": "H2", "contrast": f"silent bonus: (D-A | silent) - (D-A | other) [{fname}]",
                     "effect_pp": eff["silent"]["effect_pp"] - eff["other"]["effect_pp"],
                     "ci_lo": math.nan, "ci_hi": math.nan,
                     "n_tasks": eff["silent"]["n_tasks"] + eff["other"]["n_tasks"]})
    for m in (W, S):
        for lib, (nodoc, doc) in {"rdkit": ("A", "B"), "chemtools": ("C", "D")}.items():
            for fname in ("familiar", "obfuscated"):
                add("H3", f"docs effect {m} {lib} ({doc} - {nodoc}) [{fname}]",
                    [(1, cell(m, doc, fname)), (-1, cell(m, nodoc, fname))])
            add("H3", f"docs x familiarity {m} {lib}: (docs effect obf) - (docs effect fam)",
                [(1, cell(m, doc, "obfuscated")), (-1, cell(m, nodoc, "obfuscated")),
                 (-1, cell(m, doc, "familiar")), (1, cell(m, nodoc, "familiar"))])
    return pd.DataFrame(rows)


EFFICIENCY = {"n_turns": ("turns", 1.0), "n_code_errors": ("code errors", 1.0),
              "cost_usd": ("cost (milli-USD)", 1000.0), "tokens_out": ("output tokens", 1.0)}


def efficiency(df: pd.DataFrame, n_boot: int = 2000, weak: str = "haiku", strong: str = "sonnet") -> pd.DataFrame:
    """Same contrasts on process outcomes, where a ceiling on success cannot hide differences."""
    rows = []

    def cell(m, c, f):
        return {"model": m, "condition": c, "familiarity": f}

    specs = []
    for f in ("familiar", "obfuscated"):
        for m in (weak, strong):
            specs.append((f"{m} D - A [{f}]", [(1, cell(m, "D", f)), (-1, cell(m, "A", f))]))
            specs.append((f"{m} B - A (docs, raw) [{f}]", [(1, cell(m, "B", f)), (-1, cell(m, "A", f))]))
        specs.append((f"{strong} A - {weak} A [{f}]", [(1, cell(strong, "A", f)), (-1, cell(weak, "A", f))]))
    for col, (label, scale) in EFFICIENCY.items():
        for name, w in specs:
            r = contrast(df, w, n_boot, value=col, scale=scale)
            rows.append({"outcome": label, "contrast": name, "effect": r["effect_pp"], "ci_lo": r["ci_lo"],
                         "ci_hi": r["ci_hi"], "n_tasks": r["n_tasks"]})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- model ladder

def ladder_order(df: pd.DataFrame, ladder: list[str] | None = None) -> list[str]:
    """Models weakest to strongest: as given, else by raw-RDKit (A) success pooled over familiarity."""
    have = [m for m in df["model"].unique() if set("ABCD") <= set(df.loc[df["model"] == m, "condition"])]
    if ladder:
        return [m for m in ladder if m in have]
    a = df[df["condition"].eq("A") & df["model"].isin(have)].groupby("model")["correct"].mean()
    return list(a.sort_values().index)


def ladder_table(df: pd.DataFrame, models: list[str], n_boot: int = 2000) -> pd.DataFrame:
    """Per model and familiarity: success in A-D and the interface/docs effects with task-bootstrap CIs."""
    rows = []
    for m in models:
        for f in ("familiar", "obfuscated"):
            def c(cond, m=m, f=f):
                return {"model": m, "condition": cond, "familiarity": f}
            sub = df[df["model"].eq(m) & df["familiarity"].eq(f)]
            r = {"model": m, "familiarity": f,
                 **{f"succ_{k}": 100 * sub.loc[sub["condition"].eq(k), "correct"].mean() for k in "ABCD"}}
            for name, w, frame in (("interface D-A", [(1, c("D")), (-1, c("A"))], df),
                                   ("wrapper C-A", [(1, c("C")), (-1, c("A"))], df),
                                   ("docs B-A", [(1, c("B")), (-1, c("A"))], df),
                                   ("interface D-A silent", [(1, c("D")), (-1, c("A"))], df[df["silent"]]),
                                   ("interface D-A other", [(1, c("D")), (-1, c("A"))], df[~df["silent"]])):
                e = contrast(frame, w, n_boot)
                r[name] = e["effect_pp"]
                r[name + " lo"], r[name + " hi"] = e["ci_lo"], e["ci_hi"]
            rows.append(r)
    return pd.DataFrame(rows)


def tier_equivalence(df: pd.DataFrame, models: list[str], n_boot: int = 2000) -> pd.DataFrame:
    """H1 on the ladder: weaker model WITH the interface (D) vs every stronger model WITHOUT it (A).
    A CI above zero means the interface beats that model upgrade; one spanning zero means 'about equal'."""
    rows = []
    for i, w in enumerate(models):
        for s in models[i + 1:]:
            for f in ("familiar", "obfuscated"):
                wd = {"model": w, "condition": "D", "familiarity": f}
                wa = {"model": w, "condition": "A", "familiarity": f}
                sa = {"model": s, "condition": "A", "familiarity": f}
                gap = contrast(df, [(1, wd), (-1, sa)], n_boot)
                ie = contrast(df, [(1, wd), (-1, wa)], n_boot)
                me = contrast(df, [(1, sa), (-1, wa)], n_boot)
                cw = df[df["model"].eq(w) & df["condition"].eq("D") & df["familiarity"].eq(f)]["cost_usd"].mean()
                cs = df[df["model"].eq(s) & df["condition"].eq("A") & df["familiarity"].eq(f)]["cost_usd"].mean()
                verdict = ("interface better" if gap["ci_lo"] > 0 else
                           "upgrade better" if gap["ci_hi"] < 0 else "about equal")
                rows.append({"weak": w, "strong": s, "familiarity": f,
                             "interface_effect": ie["effect_pp"], "model_effect": me["effect_pp"],
                             "weakD_minus_strongA": gap["effect_pp"], "lo": gap["ci_lo"], "hi": gap["ci_hi"],
                             "verdict": verdict, "cost_ratio_strongA_over_weakD": cs / cw if cw else math.nan})
    return pd.DataFrame(rows)


def outcome_table(df: pd.DataFrame) -> pd.DataFrame:
    """How episodes end: correct, wrong submitted answer (the silent-failure signature), or ran out."""
    d = df.assign(wrong_answer=df["status"].eq("answered") & ~df["correct"].astype(bool),
                  out_of_turns=df["status"].eq("max_turns"),
                  no_answer=~df["status"].isin(["answered", "max_turns"]))
    return (d.groupby(CELL).agg(n=("correct", "size"), correct=("correct", "mean"),
                                wrong_answer=("wrong_answer", "mean"), out_of_turns=("out_of_turns", "mean"),
                                no_answer=("no_answer", "mean")).reset_index())


def plot_ladder(df: pd.DataFrame, models: list[str], out: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    style = {"A": ("A raw", "#b23a3a", "o", "-"), "B": ("B raw+docs", "#e39a5d", "s", "--"),
             "C": ("C wrapper", "#6b9bd1", "^", "--"), "D": ("D wrapper+docs", "#1f4e8c", "D", "-")}
    fig, axes = plt.subplots(1, 2, figsize=(11, 4), sharey=True)
    x = np.arange(len(models))
    for ax, f in zip(axes, ("familiar", "obfuscated")):
        for cond, (lab, col, mk, ls) in style.items():
            ys, los, his = [], [], []
            for m in models:
                sub = df[df["model"].eq(m) & df["condition"].eq(cond) & df["familiarity"].eq(f)]
                k, n = int(sub["correct"].sum()), len(sub)
                p = k / n if n else np.nan
                lo, hi = wilson(k, n)
                ys.append(p); los.append(max(p - lo, 0)); his.append(max(hi - p, 0))
            ax.errorbar(x, ys, yerr=[np.nan_to_num(los), np.nan_to_num(his)], label=lab, color=col,
                        marker=mk, ls=ls, capsize=3, lw=1.6, ms=5)
        ax.set_xticks(x, models)
        ax.set_title(f"{f} library")
        ax.set_xlabel("model (weakest to strongest)")
        ax.set_ylim(-0.02, 1.04)
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].set_ylabel("task success rate (95% Wilson CI)")
    axes[1].legend(frameon=False, fontsize=8, loc="lower right")
    fig.tight_layout()
    fig.savefig(out, dpi=200, bbox_inches="tight")
    plt.close(fig)


def plot_frontier(t: pd.DataFrame, models: list[str], out: Path) -> None:
    """Cost per episode vs success: does a cheap model + good interface reach the frontier?"""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import matplotlib.ticker  # noqa: F401

    t = t[t["model"].isin(models)].copy()
    t["cost_per_ep"] = t["cost_usd"] / t["n"]
    cmap = plt.get_cmap("viridis", len(models))
    marker = {"A": "o", "B": "s", "C": "^", "D": "D"}
    fig, axes = plt.subplots(1, 2, figsize=(11, 4), sharey=True)
    for ax, f in zip(axes, ("familiar", "obfuscated")):
        for i, m in enumerate(models):
            for _, r in t[t["model"].eq(m) & t["familiarity"].eq(f)].iterrows():
                ax.scatter(1000 * r["cost_per_ep"], r["success"], color=cmap(i), marker=marker[r["condition"]],
                           s=46, edgecolor="k", lw=0.4, label=m if r["condition"] == "A" else None)
        ax.set_xscale("log")
        ticks = [0.3, 0.5, 1, 2, 5, 10, 20]
        ax.xaxis.set_major_locator(matplotlib.ticker.FixedLocator(ticks))
        ax.xaxis.set_minor_locator(matplotlib.ticker.NullLocator())
        ax.xaxis.set_major_formatter(matplotlib.ticker.FixedFormatter([str(v) for v in ticks]))
        ax.set_xlabel("cost per episode (milli-USD, log scale)")
        ax.set_title(f"{f} library", fontsize=10)
        ax.set_ylim(-0.02, 1.05)
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].set_ylabel("task success rate")
    axes[0].legend(frameon=False, fontsize=8, loc="lower left", title="model", title_fontsize=8)
    from matplotlib.lines import Line2D
    names = {"A": "A raw", "B": "B raw+docs", "C": "C wrapper", "D": "D wrapper+docs"}
    axes[1].legend([Line2D([], [], ls="", marker=mk, color="#888", markeredgecolor="k") for mk in marker.values()],
                   [names[k] for k in marker], frameon=False, fontsize=8, loc="lower left", title="condition",
                   title_fontsize=8)
    fig.tight_layout()
    fig.savefig(out, dpi=200, bbox_inches="tight")
    plt.close(fig)


# ---------------------------------------------------------------- figures

def plot_cells(t: pd.DataFrame, out: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    models = list(t["model"].unique())
    fig, axes = plt.subplots(1, len(models), figsize=(5 * len(models), 3.6), sharey=True, squeeze=False)
    colors = {"familiar": "#3b6ea8", "obfuscated": "#d08a2e"}
    for ax, m in zip(axes[0], models):
        sub = t[t["model"] == m]
        conds = sorted(sub["condition"].unique())
        x = np.arange(len(conds))
        for j, fam in enumerate(("familiar", "obfuscated")):
            s = sub[sub["familiarity"] == fam].set_index("condition").reindex(conds)
            y = s["success"].to_numpy()
            err = np.nan_to_num(np.clip(np.vstack([y - s["ci_lo"].to_numpy(), s["ci_hi"].to_numpy() - y]), 0, None))
            y = np.nan_to_num(y)
            ax.bar(x + (j - 0.5) * 0.38, y, 0.36, yerr=err, capsize=3, color=colors[fam], label=fam)
        ax.set_xticks(x, [{"A": "A raw", "B": "B raw+docs", "C": "C wrapper", "D": "D wrapper+docs"}[c] for c in conds],
                      fontsize=8)
        ax.set_title(m)
        ax.set_ylim(0, 1)
        ax.spines[["top", "right"]].set_visible(False)
    axes[0][0].set_ylabel("task success rate (95% Wilson CI)")
    axes[0][0].legend(frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig(out, dpi=200, bbox_inches="tight")
    plt.close(fig)


def plot_effects(h: pd.DataFrame, out: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    h = h.dropna(subset=["ci_lo"]).iloc[::-1]
    fig, ax = plt.subplots(figsize=(8, 0.28 * len(h) + 1))
    y = np.arange(len(h))
    ax.errorbar(h["effect_pp"], y, xerr=[h["effect_pp"] - h["ci_lo"], h["ci_hi"] - h["effect_pp"]],
                fmt="o", color="#333", ms=4, capsize=2)
    ax.axvline(0, color="#999", lw=0.8)
    ax.set_yticks(y, h["contrast"], fontsize=7)
    ax.set_xlabel("effect on success rate (percentage points, 95% task-bootstrap CI)")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(out, dpi=200, bbox_inches="tight")
    plt.close(fig)


def behavior_table(df: pd.DataFrame) -> pd.DataFrame:
    """How agents worked: introspection, blocked imports, doc searches, statuses."""
    def rate(ev):
        return df["events"].map(lambda es: any(e.startswith(ev) for e in es))
    d = df.assign(used_doc_attr=rate("introspection:dunder_doc"), used_dir=rate("introspection:dir_call"),
                  blocked_import=rate("blocked_import"), max_turns=df["status"].eq("max_turns"))
    return d.groupby(CELL).agg(n=("correct", "size"), docs_searches=("n_doc_searches", "mean"),
                               used___doc__=("used_doc_attr", "mean"), used_dir=("used_dir", "mean"),
                               blocked_import=("blocked_import", "mean"), hit_max_turns=("max_turns", "mean"),
                               ).reset_index()


def _md(df: pd.DataFrame, floatfmt: str = "{:.2f}") -> str:
    cols = list(df.columns)
    out = ["| " + " | ".join(map(str, cols)) + " |", "|" + "---|" * len(cols)]
    for _, r in df.iterrows():
        out.append("| " + " | ".join(floatfmt.format(v) if isinstance(v, float) else str(v) for v in r) + " |")
    return "\n".join(out)


def write_report(out_dir: Path, df, t, th, h, e, b, weak, strong, lad=None, teq=None, oc=None) -> None:
    lines = [f"# Results ({len(df)} episodes; weak = {weak}, strong = {strong})", "",
             "Generated by `ifbench analyze`. Effects are percentage points (success) or raw units (efficiency), "
             "averaged over tasks, with 95% bootstrap CIs that resample tasks.", "",
             "## Success by cell (all tasks)", "",
             _md(t[CELL + ["n", "success", "ci_lo", "ci_hi", "turns", "code_errors", "latency_s", "tokens_out", "cost_usd"]]), "",
             "## Success by cell (hard tier only)", "",
             _md(th[CELL + ["n", "success", "ci_lo", "ci_hi", "turns", "code_errors"]]), "",
             "## Hypothesis contrasts (success, pp)", "",
             _md(h.dropna(subset=["effect_pp"]).round(2), "{:.1f}"), "",
             "## Efficiency contrasts", "",
             _md(e.dropna(subset=["effect"]).round(3), "{:.2f}"), "",
             "## Agent behavior", "", _md(b, "{:.2f}"), "",
             "## Failures by task", "",
             _md(df[~df["correct"].astype(bool)].groupby(["task_id"] + CELL).size().rename("failures").reset_index()), ""]
    if lad is not None and len(lad):
        lines[1:1] = ["", "## Model ladder (weakest to strongest): success and effects (pp)", "",
                      _md(lad.round(1), "{:.1f}"), "",
                      "## Tier equivalence: weaker model + interface (D) vs stronger model raw (A)", "",
                      _md(teq.round(2), "{:.1f}"), "",
                      "## How episodes end", "", _md(oc, "{:.2f}"), ""]
    (out_dir / "report.md").write_text("\n".join(lines))


def main(episodes: Path, out_dir: Path, n_boot: int = 2000, weak: str = "haiku", strong: str = "sonnet",
         ladder: list[str] | None = None) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    df = load(episodes)
    if df.empty:
        print("no usable episodes yet")
        return
    t = cell_table(df)
    t.to_csv(out_dir / "cells.csv", index=False)
    th = cell_table(df[df["hard"]]) if df["hard"].any() else t.iloc[0:0]
    th.to_csv(out_dir / "cells_hard.csv", index=False)
    h = hypotheses(df, n_boot, weak, strong)
    h.to_csv(out_dir / "hypotheses.csv", index=False)
    e = efficiency(df, n_boot, weak, strong)
    e.to_csv(out_dir / "efficiency.csv", index=False)
    b = behavior_table(df)
    b.to_csv(out_dir / "behavior.csv", index=False)
    by_task = df.pivot_table(index="task_id", columns=CELL, values="correct", aggfunc="mean")
    by_task.to_csv(out_dir / "by_task.csv")
    models = ladder_order(df, ladder)
    lad = ladder_table(df, models, n_boot)
    lad.to_csv(out_dir / "ladder.csv", index=False)
    teq = tier_equivalence(df, models, n_boot)
    teq.to_csv(out_dir / "tier_equivalence.csv", index=False)
    oc = outcome_table(df)
    oc.to_csv(out_dir / "outcomes.csv", index=False)
    write_report(out_dir, df, t, th, h, e, b, weak, strong, lad, teq, oc)
    if len(models) >= 2:
        plot_ladder(df, models, out_dir / "ladder.png")
        plot_ladder(df[df["hard"]], models, out_dir / "ladder_hard.png")
        plot_frontier(t, models, out_dir / "frontier.png")
    pd.set_option("display.width", 200)
    print(t[CELL + ["n", "success", "ci_lo", "ci_hi", "turns", "code_errors", "doc_searches", "cost_usd"]]
          .round(3).to_string(index=False))
    plot_cells(t, out_dir / "success_by_cell.png")
    if len(th):
        plot_cells(th, out_dir / "success_by_cell_hard.png")
    plot_effects(h, out_dir / "effects.png")
    print(f"\nwrote {out_dir}/report.md plus CSVs and figures")
