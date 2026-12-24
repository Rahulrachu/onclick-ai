from onclick.agent import clip_result, MAX_RESULT_CHARS
from onclick.llm import LLMReply, ToolCall
from tests.test_agent import make


def test_clip_keeps_head_and_tail():
    t = "A" * 50000 + "END"
    out = clip_result(t)
    assert len(out) < MAX_RESULT_CHARS + 100
    assert out.startswith("AAA") and out.endswith("END") and "omitted" in out


def test_short_untouched():
    assert clip_result("hello") == "hello"


def test_agent_clips_big_output(tmp_path):
    cmd = "python -c \"print('x'*60000)\""
    replies = [LLMReply(tool_calls=[ToolCall("1", "run_command", {"command": cmd})]), LLMReply(text="ok")]
    agent, _ = make(tmp_path, replies)
    agent.run("x")
    tool = [m for m in agent.messages if m.get("role") == "tool"][0]
    assert len(tool["content"]) < MAX_RESULT_CHARS + 100
