# -*- coding: utf-8 -*-

from __future__ import annotations

from dataclasses import dataclass


def _as_bool(value, default: bool) -> bool:
    if value is None or value == "":
        return default
    if isinstance(value, bool):
        return value
    return str(value).strip().lower() in {"1", "true", "yes", "on"}


def _as_float(value, default: float) -> float:
    if value is None or value == "":
        return default
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _as_int(value, default: int) -> int:
    if value is None or value == "":
        return default
    try:
        return int(float(value))
    except (TypeError, ValueError):
        return default


@dataclass(frozen=True)
class RuntimeConfig:
    executable_path: str = ""
    command_timeout_seconds: float = 5.0
    volume_step_percent: int = 5
    now_playing_cache_ms: int = 1500
    play_search_enabled: bool = True
    auto_start_when_not_running: bool = True
    launch_readiness_timeout_seconds: float = 15.0
    launch_poll_interval_ms: int = 500


def runtime_config(raw: dict | None) -> RuntimeConfig:
    data = raw or {}
    return RuntimeConfig(
        executable_path=str(data.get("spotifastExecutablePath") or "").strip(),
        command_timeout_seconds=_as_float(data.get("commandTimeoutSeconds"), 5.0),
        volume_step_percent=_as_int(data.get("volumeStepPercent"), 5),
        now_playing_cache_ms=_as_int(data.get("nowPlayingCacheMs"), 1500),
        play_search_enabled=_as_bool(data.get("playSearchEnabled"), True),
        auto_start_when_not_running=_as_bool(data.get("autoStartWhenNotRunning"), True),
        launch_readiness_timeout_seconds=_as_float(
            data.get("launchReadinessTimeoutSeconds"), 15.0
        ),
        launch_poll_interval_ms=_as_int(data.get("launchPollIntervalMs"), 500),
    )
