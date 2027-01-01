from src.guardrails import final_action


def test_problems_send_approval_to_investigate():
    assert final_action("approve", ["over_limit"]) == "investigate"


def test_no_problems_keeps_approve():
    assert final_action("approve", []) == "approve"


def test_no_problems_keeps_hold():
    assert final_action("hold", []) == "hold"