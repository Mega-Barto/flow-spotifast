# -*- coding: utf-8 -*-

import subprocess

import pytest

from plugin.errors import CommandFailed, CommandTimeout, NotRunning
from plugin.spotifast_cli import SpotifastClient, is_not_running, is_spotify_link


class Result:
    def __init__(self, code=0, stdout="", stderr=""):
        self.returncode = code
        self.stdout = stdout
        self.stderr = stderr


def test_not_running_detection():
    assert is_not_running(
        1, "Spotifast is not running or does not support remote control: no"
    )
    assert not is_not_running(0, "not running")
    assert not is_not_running(1, "bad argument")


def test_spotify_link_validation():
    assert is_spotify_link("spotify:track:abc")
    assert is_spotify_link("https://open.spotify.com/album/abc")
    assert not is_spotify_link("https://example.com")


def test_control_uses_argument_list_without_shell():
    seen = {}

    def runner(argv, **kwargs):
        seen["argv"] = argv
        seen["kwargs"] = kwargs
        return Result(stdout="ok")

    client = SpotifastClient("C:/Apps/spotifast.exe", runner=runner)
    client.run_control(["now-playing", "--raw"])
    assert seen["argv"] == ["C:/Apps/spotifast.exe", "now-playing", "--raw"]
    assert seen["kwargs"]["shell"] is False


def test_other_failures_are_not_treated_as_not_running():
    def runner(argv, **kwargs):
        return Result(2, stderr="volume out of range")

    client = SpotifastClient("spotifast", runner=runner)
    with pytest.raises(CommandFailed):
        client.run_control(["volume", "400"])


def test_auto_start_retries_the_original_command_once():
    calls = []
    launched = []

    def runner(argv, **kwargs):
        calls.append(argv[1:])
        if argv[1:] == ["play"]:
            if calls.count(["play"]) == 1:
                return Result(
                    1,
                    stderr="Spotifast is not running or does not support remote control: down",
                )
            return Result(0)
        if argv[1:] == ["show"]:
            return Result(0)
        raise AssertionError(argv)

    def popen(argv, **kwargs):
        launched.append((argv, kwargs["shell"]))
        return object()

    client = SpotifastClient(
        "C:/Apps/spotifast.exe", runner=runner, popen=popen, sleeper=lambda _s: None
    )
    client.run_with_retry(["play"], link="spotify:track:abc")
    assert launched == [(["C:/Apps/spotifast.exe", "spotify:track:abc"], False)]
    assert calls == [["play"], ["show"], ["play"]]


def test_auto_start_can_be_disabled():
    def runner(argv, **kwargs):
        return Result(1, stderr="Spotifast is not running")

    client = SpotifastClient("spotifast", auto_start=False, runner=runner)
    with pytest.raises(NotRunning):
        client.run_with_retry(["pause"])


def test_launch_timeout_is_bounded():
    state = {"t": 0.0}

    def runner(argv, **kwargs):
        return Result(1, stderr="Spotifast is not running")

    def sleeper(seconds):
        state["t"] += seconds

    client = SpotifastClient(
        "spotifast",
        launch_timeout=1,
        poll_interval=0.5,
        runner=runner,
        popen=lambda *args, **kwargs: object(),
        sleeper=sleeper,
        clock=lambda: state["t"],
    )
    with pytest.raises(CommandTimeout):
        client.ensure_running()
    assert state["t"] >= 1


def test_subprocess_timeout(monkeypatch):
    def runner(*args, **kwargs):
        raise subprocess.TimeoutExpired(cmd=args[0], timeout=1)

    client = SpotifastClient("spotifast", runner=runner)
    with pytest.raises(CommandTimeout):
        client.run_control(["show"])
