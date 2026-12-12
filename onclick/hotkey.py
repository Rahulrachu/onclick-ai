"""Global hotkey (Windows RegisterHotKey via ctypes, no extra dependency)."""
from __future__ import annotations

import sys
import threading

MODS = {"alt": 0x1, "ctrl": 0x2, "control": 0x2, "shift": 0x4, "win": 0x8}
KEYS = {"space": 0x20, "enter": 0x0D, "tab": 0x09}
MOD_NOREPEAT = 0x4000


def parse(combo: str) -> tuple[int, int]:
    """'ctrl+alt+space' -> (modifiers, virtual-key). Raises ValueError if invalid."""
    mods, key = 0, None
    for part in (p.strip().lower() for p in combo.split("+")):
        if not part:
            raise ValueError(f"bad hotkey: {combo!r}")
        if part in MODS:
            mods |= MODS[part]
        elif part in KEYS:
            key = KEYS[part]
        elif len(part) == 1 and part.isalnum():
            key = ord(part.upper())
        elif part[0] == "f" and part[1:].isdigit() and 1 <= int(part[1:]) <= 24:
            key = 0x70 + int(part[1:]) - 1
        else:
            raise ValueError(f"unknown key {part!r} in {combo!r}")
    if key is None or not mods:
        raise ValueError(f"hotkey needs a modifier and a key: {combo!r}")
    return mods, key


def start(combo: str, callback) -> bool:
    """Listen for the hotkey on a daemon thread. Returns False if unsupported/taken."""
    if sys.platform != "win32":
        return False
    import ctypes
    from ctypes import wintypes

    mods, key = parse(combo)
    ok = threading.Event()
    result = {"ok": False}

    def loop():
        u = ctypes.windll.user32
        if not u.RegisterHotKey(None, 1, mods | MOD_NOREPEAT, key):
            ok.set()
            return
        result["ok"] = True
        ok.set()
        msg = wintypes.MSG()
        while u.GetMessageW(ctypes.byref(msg), None, 0, 0) != 0:
            if msg.message == 0x0312:  # WM_HOTKEY
                try:
                    callback()
                except Exception:
                    pass

    threading.Thread(target=loop, daemon=True).start()
    ok.wait(2)
    return result["ok"]
