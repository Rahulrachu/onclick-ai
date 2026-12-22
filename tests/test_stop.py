from onclick.llm import LLMReply, ToolCall
from tests.test_agent import make


def test_stop_mid_turn_still_answers_every_tool_call(tmp_path):
    replies = [LLMReply(tool_calls=[ToolCall("a", "run_command", {"command": "echo 1"}),
                                    ToolCall("b", "run_command", {"command": "echo 2"})])]
    agent, _ = make(tmp_path, replies, max_steps=4)
    orig = agent._execute
    def stopping(name, args):
        agent.stop()
        return orig(name, args)
    agent._execute = stopping
    assert agent.run("x") == "Stopped."
    tool_ids = [m["tool_call_id"] for m in agent.messages if m.get("role") == "tool"]
    assert tool_ids == ["a", "b"]
    assert "Skipped" in agent.messages[-1]["content"]
