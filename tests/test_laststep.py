from onclick.llm import LLMReply, ToolCall
from tests.test_agent import make


def test_last_step_asks_for_summary(tmp_path):
    replies = [LLMReply(tool_calls=[ToolCall(str(i), "run_command", {"command": "echo hi"})]) for i in range(3)]
    replies.append(LLMReply(text="summary"))
    agent, _ = make(tmp_path, replies, max_steps=4)
    assert agent.run("x") == "summary"
    last_seen = agent.client.seen[-1]
    assert "last step" in last_seen[-1]["content"]
