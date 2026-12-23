from onclick import history


def test_history_roundtrip(tmp_path, monkeypatch):
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path))
    monkeypatch.setenv("APPDATA", str(tmp_path))
    cid = history.new_id()
    history.add_turn(cid, "tidy my downloads", "Done, 12 files moved.")
    history.add_turn(cid, "now undo", "Undone.")
    chats = history.list_chats()
    assert chats[0]["id"] == cid and chats[0]["turns"] == 2 and chats[0]["title"] == "tidy my downloads"
    msgs = history.as_messages(history.load(cid)["turns"])
    assert [m["role"] for m in msgs] == ["user", "assistant", "user", "assistant"]
    history.delete(cid)
    assert history.list_chats() == [] and history.load(cid) is None
    assert history.load("../../etc/passwd") is None


def test_history_search(tmp_path, monkeypatch):
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path))
    monkeypatch.setenv("APPDATA", str(tmp_path))
    a, b = history.new_id(), history.new_id()
    history.add_turn(a, "tidy my downloads", "Moved 12 files.")
    history.add_turn(b, "render a house", "Saved house.png")
    assert len(history.list_chats()) == 2
    assert [c["id"] for c in history.list_chats("HOUSE")] == [b]
    assert [c["id"] for c in history.list_chats("12 files")] == [a]
    assert history.list_chats("zzz") == []


def test_answer_for_event_saves_failed_runs():
    assert history.answer_for_event("done", {"text": "ok"}) == "ok"
    assert history.answer_for_event("done", {"text": ""}) is None
    assert "boom" in history.answer_for_event("error", {"text": "boom"})
    assert history.answer_for_event("say", {"text": "x"}) is None


def test_ui_has_keyboard_shortcuts():
    from pathlib import Path
    html = (Path(__file__).parent.parent / "onclick" / "ui" / "index.html").read_text(encoding="utf-8")
    for needle in ("ctrlKey&&k==='n'", "ctrlKey&&k==='h'", "'Escape'"):
        assert needle in html


def test_export_markdown(tmp_path, monkeypatch):
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path))
    monkeypatch.setenv("APPDATA", str(tmp_path))
    cid = history.new_id()
    history.add_turn(cid, "render a house", "Saved house.png")
    md = history.export_markdown(cid)
    assert "render a house" in md and "Saved house.png" in md and md.startswith("# ")
    assert history.export_markdown("nope") is None


def test_rename_chat(tmp_path, monkeypatch):
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path))
    monkeypatch.setenv("APPDATA", str(tmp_path))
    cid = history.new_id()
    history.add_turn(cid, "tidy my downloads", "Done.")
    assert history.rename(cid, "  Downloads   cleanup ")
    assert history.list_chats()[0]["title"] == "Downloads cleanup"
    assert not history.rename(cid, "   ") and not history.rename("nope", "x")
    assert len(history.load(cid)["turns"]) == 1


def test_as_messages_caps_context():
    turns = [{"prompt": f"p{i}", "answer": "x" * 5000} for i in range(30)]
    msgs = history.as_messages(turns)
    assert len(msgs) == 2 * history.MAX_CONTEXT_TURNS
    assert msgs[0]["content"] == "p18"
    assert len(msgs[1]["content"]) < 2100 and msgs[1]["content"].endswith("[shortened]")
