from onclick.llm import LLMReply, ToolCall
from onclick.safety import has_card_number
from tests.test_agent import make


def test_luhn_detection():
    assert has_card_number("4242 4242 4242 4242")
    assert has_card_number("card: 5555-5555-5555-4444 exp 12/30")
    assert not has_card_number("order 1234567890123")
    assert not has_card_number("call 9876543210")


def test_agent_refuses_to_type_card(tmp_path):
    agent, _ = make(tmp_path, [
        LLMReply(tool_calls=[ToolCall("1", "type_text", {"text": "4242424242424242"})]),
        LLMReply(text="ok"),
    ])
    agent.run("pay")
    out = [m["content"] for m in agent.messages if m["role"] == "tool"][0]
    assert "Refused" in out and "card number" in out
