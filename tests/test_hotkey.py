import pytest
from onclick import hotkey


def test_parse_default():
    assert hotkey.parse("ctrl+alt+space") == (0x2 | 0x1, 0x20)


def test_parse_letter_and_fkey():
    assert hotkey.parse("Win+Shift+K") == (0x8 | 0x4, ord("K"))
    assert hotkey.parse("ctrl+F9") == (0x2, 0x78)


@pytest.mark.parametrize("bad", ["space", "ctrl+", "ctrl+alt", "ctrl+nope", ""])
def test_parse_rejects(bad):
    with pytest.raises(ValueError):
        hotkey.parse(bad)


def test_start_unsupported_off_windows(monkeypatch):
    monkeypatch.setattr(hotkey.sys, "platform", "linux")
    assert hotkey.start("ctrl+alt+space", lambda: None) is False
