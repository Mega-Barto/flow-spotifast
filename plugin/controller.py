# -*- coding: utf-8 -*-

from __future__ import annotations

from plugin.cache import invalidate, read_now_playing, write_now_playing
from plugin.commands_parser import parse_query
from plugin.config import RuntimeConfig
from plugin.errors import InvalidArgument, NotRunning, ParseError, SpotifastError
from plugin.models import parse_devices, parse_now_playing
from plugin.presenter import (
    action_result,
    context_results,
    dashboard_actions,
    device_results,
    error_result,
    help_results,
    now_playing_result,
    status_line,
)
from plugin.spotifast_cli import SpotifastClient


def _client(config: RuntimeConfig, **overrides) -> SpotifastClient:
    return SpotifastClient.from_config(config, **overrides)


def _failure(exc: SpotifastError, config: RuntimeConfig) -> list[dict]:
    can_open = isinstance(exc, NotRunning) and not config.auto_start_when_not_running
    return error_result(str(exc), can_open=can_open or isinstance(exc, NotRunning))


def load_now_playing(client: SpotifastClient, config: RuntimeConfig, allow_start: bool):
    cached = read_now_playing(config.now_playing_cache_ms)
    if cached is not None:
        return cached
    result = client.run_with_retry(["now-playing", "--raw"], allow_start=allow_start)
    raw = result.stdout or ""
    write_now_playing(raw)
    return parse_now_playing(raw)


def dashboard(client: SpotifastClient, config: RuntimeConfig) -> list[dict]:
    results = []
    try:
        snapshot = load_now_playing(client, config, allow_start=False)
        results.append(now_playing_result(snapshot))
        if snapshot.is_active:
            results.append(
                {
                    "Title": status_line(snapshot),
                    "SubTitle": snapshot.device or "Spotifast",
                    "IcoPath": "assets/favicon.ico",
                }
            )
    except NotRunning as exc:
        results.extend(error_result(str(exc), can_open=True))
    except SpotifastError as exc:
        results.extend(error_result(str(exc)))
    results.extend(dashboard_actions(config.volume_step_percent))
    return results


def _devices_from(raw: str):
    try:
        return parse_devices(raw)
    except ValueError as exc:
        raise ParseError("Could not read the device list from Spotifast.") from exc


def list_devices(client: SpotifastClient, config: RuntimeConfig) -> list[dict]:
    result = client.run_with_retry(["devices", "--raw"], allow_start=True)
    devices = _devices_from(result.stdout or "")
    if not devices:
        result = client.run_control(["devices", "--raw"])
        devices = _devices_from(result.stdout or "")
    return device_results(devices)


def handle_query(
    query: str, config: RuntimeConfig, client: SpotifastClient | None = None
) -> list[dict]:
    try:
        intent = parse_query(query, volume_step=config.volume_step_percent)
    except InvalidArgument as exc:
        return error_result(str(exc))

    if intent.kind == "help":
        return help_results(intent.message)
    if intent.kind == "search" and not config.play_search_enabled:
        return help_results("Search playback is disabled in settings.")

    try:
        active = client or _client(config)
    except SpotifastError as exc:
        return error_result(str(exc))

    try:
        if intent.kind == "dashboard":
            return dashboard(active, config)
        if intent.kind == "now":
            snapshot = load_now_playing(active, config, allow_start=True)
            return [
                now_playing_result(snapshot),
                {
                    "Title": status_line(snapshot),
                    "SubTitle": "sf now",
                    "IcoPath": "assets/favicon.ico",
                },
            ]
        if intent.kind == "devices":
            return list_devices(active, config)
        if intent.kind == "open":
            return [
                action_result(
                    "Open Spotifast", "Start Spotifast if it is closed", ["__open__"]
                )
            ]
        if intent.kind in {"action", "search", "uri", "transfer"}:
            subtitle = "Press Enter to run"
            if config.auto_start_when_not_running:
                subtitle = "Press Enter to run. Spotifast starts automatically if it is closed."
            return [
                action_result(
                    intent.query or "Run", subtitle, intent.argv, link=intent.link
                )
            ]
    except ParseError as exc:
        return error_result(str(exc))
    except SpotifastError as exc:
        return _failure(exc, config)

    return help_results()


def execute(
    argv: list[str],
    config: RuntimeConfig,
    link: str = "",
    client: SpotifastClient | None = None,
) -> None:
    active = client or _client(config)
    if argv == ["__open__"]:
        active.ensure_running(link or None)
        return
    spotify_link = link or None
    if not spotify_link and len(argv) >= 2 and argv[0] == "play-uri":
        spotify_link = argv[1]
    active.run_with_retry(argv, link=spotify_link, allow_start=True)
    invalidate()


def context_menu() -> list[dict]:
    return context_results()
