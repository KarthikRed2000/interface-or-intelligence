"""The agent loop with a fake Anthropic SDK: checks message shapes and budget booking, at no cost."""
from types import SimpleNamespace as NS

from ifbench.agent import run_episode
from ifbench.budget import Budget, Price
from ifbench.models.anthropic_client import AnthropicClient
from ifbench.tasks import TASKS_BY_ID, compute_ground_truth


class FakeMessages:
    def __init__(self):
        self.calls = []
        self.script = [
            [NS(type="thinking", thinking="", signature="s"),
             NS(type="tool_use", id="t1", name="run_python",
                input={"code": "import chemtools as ct\nct.molecular_weight('CC(C)Cc1ccc(cc1)C(C)C(=O)O')"})],
            [NS(type="text", text="Done."), NS(type="tool_use", id="t2", name="submit_answer", input={"answer": "206.285"})],
        ]

    def create(self, **kw):
        self.calls.append(kw)
        content = self.script[len(self.calls) - 1]
        return NS(content=content, stop_reason="tool_use",
                  usage=NS(input_tokens=1000, output_tokens=200, cache_creation_input_tokens=500,
                           cache_read_input_tokens=2000))


def test_episode_with_fake_claude(tmp_path):
    client = AnthropicClient("haiku", "claude-haiku-5-5", max_tokens=8000, effort="medium")
    fake = FakeMessages()
    client._client = NS(messages=fake)
    price = Price(0.10, 0.50, 0.125, 0.01)
    budget = Budget(1.0, tmp_path / "spend.json")
    task = TASKS_BY_ID["mw_basic"]
    res, transcript = run_episode(client, price, budget, task, compute_ground_truth()["mw_basic"], "C",
                                  "familiar", 0)
    assert res.status == "answered" and res.correct and res.n_code_runs == 1
    first, second = fake.calls
    assert first["output_config"] == {"effort": "medium"} and first["cache_control"] == {"type": "ephemeral"}
    assert [t["name"] for t in first["tools"]] == ["run_python", "submit_answer"]  # condition C: no docs tool
    # Second request replays the assistant content unchanged (thinking block first), then the tool result.
    assert second["messages"][1]["content"][0].type == "thinking"
    tr = second["messages"][2]["content"][0]
    assert tr["type"] == "tool_result" and tr["tool_use_id"] == "t1" and "206.28" in tr["content"]
    expected = 2 * price.cost(NS(input_tokens=1000, output_tokens=200, cache_write_tokens=500, cache_read_tokens=2000))
    assert abs(budget.spent - expected) < 1e-12 and abs(res.cost_usd - expected) < 1e-12


def test_budget_cap_stops_episode(tmp_path):
    client = AnthropicClient("sonnet", "claude-sonnet-5-5")
    client._client = NS(messages=FakeMessages())
    budget = Budget(0.01, tmp_path / "spend.json")  # below one worst-case Sonnet call
    res, _ = run_episode(client, Price(2, 10, 2.5, 0.1), budget, TASKS_BY_ID["mw_basic"], 206.285, "A", "familiar", 0)
    assert res.status == "budget" and budget.spent == 0


class _Item(NS):
    def model_dump(self, **_kw):
        return {k: v for k, v in vars(self).items()}


class FakeResponses:
    def __init__(self):
        self.calls = []
        self.script = [
            [_Item(type="reasoning", id="r1", encrypted_content="xyz"),
             _Item(type="function_call", call_id="c1", name="run_python",
                   arguments='{"code": "import chemtools as ct\\nct.atom_count(\'CC(C)Cc1ccc(cc1)C(C)C(=O)O\')"}')],
            [_Item(type="function_call", call_id="c2", name="submit_answer", arguments='{"answer": "33"}')],
        ]

    def create(self, **kw):
        self.calls.append({**kw, "input": list(kw["input"])})
        return NS(output=self.script[len(self.calls) - 1], status="completed", incomplete_details=None,
                  usage=NS(input_tokens=3000, output_tokens=400, input_tokens_details=NS(cached_tokens=2000)))


def test_episode_with_fake_openai(tmp_path, monkeypatch):
    from ifbench.models import make_client

    monkeypatch.setenv("OPENAI_API_KEY", "sk-test-not-real")
    client = make_client("luna")
    fake = FakeResponses()
    client._client = NS(responses=fake)
    price = Price(0.10, 0.50, 0.10, 0.01)
    budget = Budget(1.0, tmp_path / "spend.json")
    res, _ = run_episode(client, price, budget, TASKS_BY_ID["total_atoms"], 33, "C", "familiar", 0)
    assert res.status == "answered" and res.correct
    first, second = fake.calls
    assert first["model"] == "gpt-6-luna" and first["store"] is False
    assert first["reasoning"] == {"effort": "medium"} and first["max_output_tokens"] == 8000
    # reasoning item replayed, then the call, then its output
    assert [i.get("type") for i in second["input"][1:]] == ["reasoning", "function_call", "function_call_output"]
    assert second["input"][3] == {"type": "function_call_output", "call_id": "c1", "output": "33\n"}
    assert res.usage["cache_read_tokens"] == 4000 and res.usage["input_tokens"] == 2000
    assert abs(res.cost_usd - 2 * (1000 * 0.10 + 2000 * 0.01 + 400 * 0.50) / 1e6) < 1e-12


def test_openai_model_requires_env_key(monkeypatch):
    import pytest
    from ifbench.models import make_client

    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    with pytest.raises(RuntimeError, match="OPENAI_API_KEY"):
        make_client("sol")
