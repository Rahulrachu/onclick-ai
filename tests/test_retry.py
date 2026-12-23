import pytest
from onclick import llm


class R:
    def __init__(self, code, headers=None, body=None, bad_json=False):
        self.status_code, self.headers, self.text = code, headers or {}, "x"
        self._b, self._bad = body, bad_json

    def json(self):
        if self._bad:
            raise ValueError("no json")
        return self._b


def test_retry_after_honored(monkeypatch):
    seq = [R(429, {"Retry-After": "7"}), R(200, body={"ok": 1})]
    sleeps = []
    monkeypatch.setattr(llm.requests, "post", lambda *a, **k: seq.pop(0))
    monkeypatch.setattr(llm.time, "sleep", sleeps.append)
    assert llm._post("u", {}, {}) == {"ok": 1}
    assert sleeps == [7.0]


def test_retry_after_capped_and_fallback():
    assert llm._retry_delay(R(429, {"Retry-After": "999"}), 0) == 60.0
    assert llm._retry_delay(R(429, {"Retry-After": "soon"}), 1) == 4
    assert llm._retry_delay(R(503), 2) == 8


def test_non_json_is_llm_error(monkeypatch):
    monkeypatch.setattr(llm.requests, "post", lambda *a, **k: R(200, bad_json=True))
    with pytest.raises(llm.LLMError):
        llm._post("u", {}, {})
