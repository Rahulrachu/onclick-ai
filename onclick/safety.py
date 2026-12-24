"""Rules for what the agent must ask before doing."""
from __future__ import annotations

import re

MONEY_WORDS = re.compile(
    r"\b(pay|payment|purchase|buy now|place (your )?order|confirm (booking|order|payment)|book now|complete booking|"
    r"checkout|check out|proceed to pay|subscribe|donate|transfer|send money|submit order)\b",
    re.I,
)
SEND_WORDS = re.compile(r"\b(send|post|publish|tweet|reply all|submit application)\b", re.I)

DESTRUCTIVE_CMD = re.compile(
    r"(\brm\s+-[a-z]*r|\brmdir\b|\bdel\b|\berase\b|remove-item|\bformat\b|diskpart|\bshutdown\b|\breg\s+delete|"
    r"stop-computer|restart-computer|clear-disk|\bmkfs|\bdd\s+if=|git\s+push\s+.*--force|git\s+reset\s+--hard|"
    r"set-executionpolicy|bcdedit|cipher\s+/w|takeown|icacls|"
    r"\brd\s+/s|taskkill|stop-process|\bnet\s+user|\breg\s+(add|import)|clear-content|"
    r"(curl|wget|iwr|invoke-webrequest)\b.*\|\s*(sh|bash|iex|invoke-expression)\b|\biex\b\s*\(|invoke-expression)",
    re.I,
)


def command_risk(args: dict) -> str | None:
    cmd = str(args.get("command", ""))
    if DESTRUCTIVE_CMD.search(cmd):
        return "This command can delete or change system data."
    return None


def click_risk(label: str) -> str | None:
    if MONEY_WORDS.search(label or ""):
        return f"Clicking \"{label.strip()[:60]}\" may spend money or confirm a booking."
    if SEND_WORDS.search(label or ""):
        return f"Clicking \"{label.strip()[:60]}\" may send or publish something in your name."
    return None


_CARD_RE = re.compile(r"(?<!\d)(?:\d[ -]?){12,18}\d(?!\d)")
TYPING_TOOLS = {"browser_type", "type_text", "ui_act"}


def _luhn(digits: str) -> bool:
    total = 0
    for i, ch in enumerate(reversed(digits)):
        d = int(ch)
        if i % 2:
            d = d * 2 - 9 if d * 2 > 9 else d * 2
        total += d
    return total % 10 == 0


def has_card_number(text: str) -> bool:
    """True when text contains a Luhn-valid 13-19 digit payment card number."""
    for m in _CARD_RE.finditer(text or ""):
        digits = re.sub(r"\D", "", m.group())
        if 13 <= len(digits) <= 19 and _luhn(digits):
            return True
    return False


def typing_refusal(name: str, args: dict) -> str | None:
    """Hard refusal (no approval can override): the agent never types payment card numbers."""
    if name in TYPING_TOOLS and has_card_number(str(args.get("text", ""))):
        return ("Refused: this looks like a payment card number. OnClick AI never types card numbers. "
                "Stop at the payment form and ask the user to enter their card details themselves.")
    return None
