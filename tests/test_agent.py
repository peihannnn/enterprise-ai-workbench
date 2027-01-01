import json
import os
import sqlite3
from pathlib import Path
from types import SimpleNamespace

import pytest

# Set a fake key before importing the agent, so no real key is needed or used.
os.environ["OPENROUTER_API_KEY"] = "fake-key-for-tests"

from src import agent

DB_FOLDER = Path(__file__).parent.parent / "db"


class FakeClient:
    """Pretends to be the AI: returns prepared replies and records each call."""

    def __init__(self, replies):
        self.replies = list(replies)
        self.calls = []
        # Lets the agent call client.chat.completions.create(...)
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=self.create))

    def create(self, **kwargs):
        # Copy the messages, because the agent keeps adding to the same list.
        self.calls.append({**kwargs, "messages": list(kwargs["messages"])})
        message = self.replies.pop(0)
        return SimpleNamespace(choices=[SimpleNamespace(message=message)])


def text_reply(text):
    return SimpleNamespace(content=text, tool_calls=None)


def tool_reply(name, **args):
    function = SimpleNamespace(name=name, arguments=json.dumps(args))
    call = SimpleNamespace(id="call-1", function=function)
    return SimpleNamespace(content=None, tool_calls=[call])


def desk_search():
    return tool_reply("search_emails", vendor_id=3, keyword="desk")


@pytest.fixture
def conn():
    """A temporary in-memory database built from the project's SQL files."""
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    for name in ["schema.sql", "seed.sql", "agent_cases.sql"]:
        conn.executescript((DB_FOLDER / name).read_text())
    yield conn
    conn.close()


@pytest.fixture
def use_replies(monkeypatch):
    """Replace the real AI client with a fake one for a single test."""

    def install(*replies):
        fake = FakeClient(replies)
        monkeypatch.setattr(agent, "client", fake)
        return fake

    return install


def test_investigate_returns_early_answer(conn, use_replies):
    fake = use_replies(
        tool_reply("check_vendor_history", vendor_id=3),
        desk_search(),
        text_reply("done early"),
    )

    assert agent.investigate(conn, "question") == "done early"
    assert len(fake.calls) == 3
    assert "Stop searching" not in str(fake.calls[-1]["messages"])


def test_investigate_summarizes_at_step_limit(conn, use_replies):
    searches = [desk_search() for _ in range(agent.MAX_STEPS)]
    fake = use_replies(*searches, text_reply("summary"))

    assert agent.investigate(conn, "question") == "summary"
    assert len(fake.calls) == agent.MAX_STEPS + 1


def test_only_summary_call_has_no_tools(conn, use_replies):
    searches = [desk_search() for _ in range(agent.MAX_STEPS)]
    fake = use_replies(*searches, text_reply("summary"))

    agent.investigate(conn, "question")

    assert all("tools" in call for call in fake.calls[:-1])
    assert "tools" not in fake.calls[-1]


def test_summary_call_includes_all_evidence(conn, use_replies):
    searches = [desk_search() for _ in range(agent.MAX_STEPS)]
    fake = use_replies(*searches, text_reply("summary"))

    agent.investigate(conn, "question")

    messages = fake.calls[-1]["messages"]
    results = [m for m in messages if isinstance(m, dict) and m["role"] == "tool"]
    assert len(results) == agent.MAX_STEPS
    assert all("cedar-payments.example" in m["content"] for m in results)
    assert "Stop searching" in messages[-1]["content"]


def test_decide_accepts_valid_action(use_replies):
    use_replies(text_reply('{"action": "investigate", "reason": "No requester"}'))

    assert agent.decide("findings").action == "investigate"


def test_decide_rejects_unknown_action(use_replies):
    use_replies(text_reply('{"action": "pay_now", "reason": "Looks fine"}'))

    with pytest.raises(ValueError):
        agent.decide("findings")

def test_guardrail_stops_wrong_approval(conn, use_replies):
    from src.rules import load_invoices

    invoices = {i["invoice_id"]: i for i in load_invoices(conn)}

    fake = use_replies(
        text_reply("The vendor raised the lamp price to $18."),
        text_reply('{"action": "approve", "reason": "The email explains it"}'),
    )

    result = agent.review_case(
        conn, invoices[905], ["price_mismatch"], "question"
    )

    assert result["ai_action"] == "approve"
    assert result["problems"] == ["price_not_approved"]
    assert result["final_action"] == "investigate"
    assert fake.calls[-1]["messages"][-1]["content"] == result["findings"]

def test_save_run_stores_both_actions(conn):
    agent.save_run(conn, {
        "invoice_id": 905,
        "findings": "The vendor raised the price.",
        "ai_action": "approve",
        "reason": "The email explains it",
        "problems": ["price_not_approved"],
        "final_action": "investigate",
    })

    row = conn.execute("SELECT * FROM agent_runs").fetchone()

    assert row["ai_action"] == "approve"
    assert row["final_action"] == "investigate"
    assert json.loads(row["problems"]) == ["price_not_approved"]
    assert not conn.in_transaction