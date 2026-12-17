
from onclick.config import Config
from onclick.context import Context
from onclick.tools import system


def _tool(ws, name="move_files"):
    ctx = Context(cfg=Config(provider="ollama", model="x"), workspace=ws)
    return next(t for t in system.tools(ctx) if t.name == name), ctx


def test_move_glob_and_no_overwrite(tmp_path):
    (tmp_path / "inbox").mkdir()
    for n in ("a.txt", "b.txt", "c.jpg"):
        (tmp_path / "inbox" / n).write_text(n)
    t, _ = _tool(tmp_path)
    out = t.func(source="inbox/*.txt", destination="inbox/text")
    assert "Moved 2" in out.text
    assert sorted(p.name for p in (tmp_path / "inbox/text").iterdir()) == ["a.txt", "b.txt"]
    assert (tmp_path / "inbox/c.jpg").exists()
    (tmp_path / "x.txt").write_text("new")
    (tmp_path / "inbox/text/x.txt").write_text("old")
    t.func(source="x.txt", destination="inbox/text")
    assert (tmp_path / "inbox/text/x.txt").read_text() == "old" and (tmp_path / "x.txt").exists()


def test_move_outside_workspace_is_gated(tmp_path):
    ws = tmp_path / "ws"
    ws.mkdir()
    t, _ = _tool(ws)
    assert t.risk_reason({"source": "a.txt", "destination": str(tmp_path / "elsewhere")})
    assert t.risk_reason({"source": "a.txt", "destination": "sub"}) is None
