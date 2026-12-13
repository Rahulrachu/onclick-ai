from onclick import tray


def test_menu_items_default_is_show():
    show, quit_ = object(), object()
    items = tray.menu_items(show, quit_)
    assert items[0] == ("Show OnClick AI", show)
    assert items[-1] == ("Quit", quit_)


def test_start_unsupported_off_windows(monkeypatch):
    monkeypatch.setattr(tray.sys, "platform", "linux")
    assert tray.start(lambda: None, lambda: None) is False
