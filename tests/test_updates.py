from onclick import updates


class R:
    def __init__(self, code, data):
        self.status_code, self._d = code, data

    def json(self):
        return self._d


def test_no_stamp_means_no_check(monkeypatch):
    monkeypatch.setattr(updates.requests, "get", lambda *a, **k: (_ for _ in ()).throw(AssertionError))
    assert updates.check(current="")["available"] is False


def test_newer_release_flags_update(monkeypatch):
    monkeypatch.setattr(updates.requests, "get", lambda *a, **k: R(200, {"published_at": "2026-12-11T10:00:00Z"}))
    assert updates.check(current="2026-12-01T10:00:00")["available"] is True


def test_same_build_is_current(monkeypatch):
    monkeypatch.setattr(updates.requests, "get", lambda *a, **k: R(200, {"published_at": "2026-12-11T10:06:00Z"}))
    assert updates.check(current="2026-12-11T10:01:00")["available"] is False


def test_private_or_offline_is_quiet(monkeypatch):
    monkeypatch.setattr(updates.requests, "get", lambda *a, **k: R(404, {}))
    assert updates.check(current="2026-12-01T10:00:00")["available"] is False
    def boom(*a, **k): raise OSError("offline")
    monkeypatch.setattr(updates.requests, "get", boom)
    r = updates.check(current="2026-12-01T10:00:00")
    assert r["available"] is False and "error" in r


def test_uses_asset_time_not_publish_time(monkeypatch):
    d = {"published_at": "2026-10-10T10:00:00Z", "assets": [{"updated_at": "2026-12-11T10:00:00Z"}]}
    monkeypatch.setattr(updates.requests, "get", lambda *a, **k: R(200, d))
    assert updates.check(current="2026-12-01T10:00:00")["available"] is True
