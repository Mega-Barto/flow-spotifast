# -*- coding: utf-8 -*-

import json

from plugin.config import RuntimeConfig
from plugin.controller import execute, handle_query
from plugin.presenter import context_results
from plugin.spotifast_cli import SpotifastClient


class Result:
    def __init__(self, code=0, stdout="", stderr=""):
        self.returncode = code
        self.stdout = stdout
        self.stderr = stderr


RAW = (
    "paused\tKarma Police\tRadiohead\tOK Computer\t1000\t2000\t12\t"
    "on\ttrack\thttps://example.test/art.jpg\tunknown\tDesk"
)


def _client(runner, popen=None):
    return SpotifastClient(
        "C:/Apps/spotifast.exe",
        runner=runner,
        popen=popen or (lambda *args, **kwargs: object()),
        sleeper=lambda _s: None,
    )


def test_play_is_a_confirmable_action_and_does_not_run_yet():
    def runner(*args, **kwargs):
        raise AssertionError("query must not execute playback")

    results = handle_query("play", RuntimeConfig(), client=_client(runner))
    assert results[0]["Title"] == "Play"
    assert results[0]["JsonRPCAction"]["parameters"] == ["play"]


def test_dashboard_reads_now_playing_and_offers_actions(monkeypatch, tmp_path):
    monkeypatch.setattr("plugin.cache.CACHE_PATH", tmp_path / "now.json")

    def runner(argv, **kwargs):
        assert argv[1:] == ["now-playing", "--raw"]
        return Result(stdout=RAW)

    results = handle_query(
        "", RuntimeConfig(now_playing_cache_ms=0), client=_client(runner)
    )
    assert "Karma Police" in results[0]["Title"]
    titles = [item["Title"] for item in results]
    assert "Play / Pause" in titles
    assert "Like" in titles
    assert results[0]["IcoPath"] == "https://example.test/art.jpg"


def test_dashboard_offers_open_when_spotifast_is_closed():
    def runner(argv, **kwargs):
        return Result(1, stderr="Spotifast is not running")

    client = _client(runner)
    client.auto_start = False
    results = handle_query("now", RuntimeConfig(), client=client)
    assert any(item["Title"] == "Open Spotifast" for item in results)


def test_search_result_points_at_play_search():
    results = handle_query(
        "search Radiohead", RuntimeConfig(), client=_client(lambda *a, **k: Result())
    )
    assert results[0]["JsonRPCAction"]["parameters"][:2] == ["play-search", "Radiohead"]


def test_search_can_be_disabled():
    results = handle_query(
        "artist Radiohead",
        RuntimeConfig(play_search_enabled=False),
        client=_client(lambda *a, **k: Result()),
    )
    assert "disabled" in results[0]["SubTitle"]


def test_devices_retry_when_the_first_list_is_empty():
    calls = {"n": 0}

    def runner(argv, **kwargs):
        calls["n"] += 1
        if calls["n"] == 1:
            return Result(stdout="[]")
        return Result(
            stdout=json.dumps(
                [
                    {
                        "id": "pc",
                        "name": "This computer",
                        "kind": "computer",
                        "active": True,
                    }
                ]
            )
        )

    results = handle_query("devices", RuntimeConfig(), client=_client(runner))
    assert calls["n"] == 2
    assert results[0]["JsonRPCAction"]["parameters"] == ["transfer", "pc"]
    assert results[0]["Title"].startswith("* ")


def test_execute_starts_app_for_open_and_invalidates_cache(monkeypatch, tmp_path):
    cache = tmp_path / "now.json"
    cache.write_text("{}", encoding="utf-8")
    monkeypatch.setattr("plugin.cache.CACHE_PATH", cache)
    launched = []

    def popen(argv, **kwargs):
        launched.append(argv)
        return object()

    def runner(argv, **kwargs):
        if argv[1:] == ["show"]:
            return Result(0)
        return Result(0)

    execute(["__open__"], RuntimeConfig(), client=_client(runner, popen=popen))
    assert launched[0] == ["C:/Apps/spotifast.exe"]
    assert cache.exists()


def test_execute_play_clears_cache(monkeypatch, tmp_path):
    cache = tmp_path / "now.json"
    cache.write_text('{"stored_at": 1, "raw": ""}', encoding="utf-8")
    monkeypatch.setattr("plugin.cache.CACHE_PATH", cache)

    def runner(argv, **kwargs):
        return Result(0)

    execute(["play-pause"], RuntimeConfig(), client=_client(runner))
    assert not cache.exists()


def test_context_actions_cover_like_and_transport():
    parameters = [item["JsonRPCAction"]["parameters"][0] for item in context_results()]
    assert parameters == ["like", "next", "previous", "show"]
