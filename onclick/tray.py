"""System tray icon (Windows, via pystray). Optional: silently disabled if unavailable."""
from __future__ import annotations

import sys
import threading


def menu_items(show, quit_) -> list[tuple[str, object]]:
    """The tray menu as (label, callback) pairs; the first is the default (double-click)."""
    return [("Show OnClick AI", show), ("Quit", quit_)]


def make_icon_image(size: int = 64):
    from PIL import Image, ImageDraw

    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse((2, 2, size - 2, size - 2), fill=(99, 102, 241, 255))
    d.ellipse((size * 0.3, size * 0.3, size * 0.7, size * 0.7), fill=(255, 255, 255, 255))
    return img


def start(show, quit_) -> bool:
    """Run the tray icon on a daemon thread. Returns False if unsupported/missing."""
    if sys.platform != "win32":
        return False
    try:
        import pystray
    except Exception:
        return False
    items = menu_items(show, quit_)
    menu = pystray.Menu(*[pystray.MenuItem(label, lambda icon, item, cb=cb: cb(), default=(i == 0))
                          for i, (label, cb) in enumerate(items)])
    icon = pystray.Icon("OnClickAI", make_icon_image(), "OnClick AI", menu)
    threading.Thread(target=icon.run, daemon=True).start()
    return True
