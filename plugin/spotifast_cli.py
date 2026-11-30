# -*- coding: utf-8 -*-
"""Spotifast process adapter.

Control verbs talk to a running instance. Starting the app is a separate
documented action: run the executable with no subcommand, or with a Spotify
link. ``show`` does not start a cold instance.
"""

from __future__ import annotations

import os
import subprocess
import time
from collections.abc import Callable

from plugin.discovery import discover_executable
from plugin.errors import (
    CommandFailed,
    CommandTimeout,
    ExecutableNotFound,
    NotRunning,
)

Runner = Callable[..., subprocess.CompletedProcess]
PopenFactory = Callable[..., subprocess.Popen]
Sleeper = Callable[[float], None]


def is_not_running(returncode: int, stderr: str) -> bool:
    if returncode == 0:
        return False
    text = (stderr or "").lower()
    return "not running" in text or "does not support remote control" in text


def is_spotify_link(value: str) -> bool:
    text = (value or "").strip()
    return (
        text.startswith("spotify:")
        or text.startswith("https://open.spotify.com/")
        or text.startswith("http://open.spotify.com/")
    )


class SpotifastClient:
    def __init__(
        self,
        executable: str,
        command_timeout: float = 5.0,
        launch_timeout: float = 15.0,
        poll_interval: float = 0.5,
        auto_start: bool = True,
        runner: Runner | None = None,
        popen: PopenFactory | None = None,
        sleeper: Sleeper | None = None,
        clock: Callable[[], float] | None = None,
    ):
        self.executable = executable
        self.command_timeout = command_timeout
        self.launch_timeout = launch_timeout
        self.poll_interval = poll_interval
        self.auto_start = auto_start
        self._runner = runner or subprocess.run
        self._popen = popen or subprocess.Popen
        self._sleep = sleeper or time.sleep
        self._clock = clock or time.monotonic

    @classmethod
    def from_config(cls, config, **overrides):
        executable = overrides.pop("executable", None) or discover_executable(
            config.executable_path
        )
        return cls(
            executable=executable,
            command_timeout=config.command_timeout_seconds,
            launch_timeout=config.launch_readiness_timeout_seconds,
            poll_interval=max(config.launch_poll_interval_ms, 0) / 1000,
            auto_start=config.auto_start_when_not_running,
            **overrides,
        )

    def run_control(self, args: list[str]) -> subprocess.CompletedProcess:
        argv = [self.executable, *args]
        try:
            result = self._runner(
                argv,
                capture_output=True,
                text=True,
                timeout=self.command_timeout,
                shell=False,
            )
        except subprocess.TimeoutExpired as exc:
            raise CommandTimeout(
                f"Spotifast timed out after {self.command_timeout:g}s."
            ) from exc
        except FileNotFoundError as exc:
            raise ExecutableNotFound(
                f"Spotifast executable is missing: {self.executable}"
            ) from exc

        stderr = result.stderr or ""
        if result.returncode != 0:
            if is_not_running(result.returncode, stderr):
                raise NotRunning(stderr.strip() or "Spotifast is not running.")
            detail = stderr.strip() or (result.stdout or "").strip()
            raise CommandFailed(
                detail or f"Spotifast exited with code {result.returncode}."
            )
        return result

    def ensure_running(self, link: str | None = None) -> None:
        argv = [self.executable]
        if link:
            if not is_spotify_link(link):
                raise CommandFailed(
                    "Refusing to open a link that is not a Spotify URI."
                )
            argv.append(link)

        flags = 0
        if os.name == "nt":
            flags = subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.CREATE_NO_WINDOW
        try:
            self._popen(
                argv,
                shell=False,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                creationflags=flags,
                close_fds=True,
            )
        except FileNotFoundError as exc:
            raise ExecutableNotFound(
                f"Spotifast executable is missing: {self.executable}"
            ) from exc

        deadline = self._clock() + self.launch_timeout
        while True:
            try:
                self.run_control(["show"])
                return
            except NotRunning:
                if self._clock() >= deadline:
                    raise CommandTimeout(
                        "Spotifast was started but was not ready before the launch timeout."
                    )
                self._sleep(self.poll_interval)
            except CommandFailed:
                # The process answered, so remote control is up even if show
                # rejected the request for another reason.
                return

    def run_with_retry(
        self, args: list[str], link: str | None = None, allow_start: bool = True
    ):
        try:
            return self.run_control(args)
        except NotRunning:
            if not (allow_start and self.auto_start):
                raise
            self.ensure_running(link)
            return self.run_control(args)
