# -*- coding: utf-8 -*-

from dataclasses import dataclass, field

from plugin.errors import InvalidArgument
from plugin.spotifast_cli import is_spotify_link

_REPEAT = {"off", "context", "track"}
_SHUFFLE = {"on", "off"}


@dataclass(frozen=True)
class Intent:
    kind: str
    argv: list[str] = field(default_factory=list)
    query: str = ""
    link: str = ""
    message: str = ""


def _volume(token: str) -> int:
    try:
        value = int(token)
    except ValueError as exc:
        raise InvalidArgument("Volume must be a number from 0 to 100.") from exc
    if value < 0 or value > 100:
        raise InvalidArgument("Volume must be between 0 and 100.")
    return value


def _seconds(token: str) -> int:
    try:
        value = int(token)
    except ValueError as exc:
        raise InvalidArgument(
            "Seek position must be a whole number of seconds."
        ) from exc
    if value < -86400 or value > 86400:
        raise InvalidArgument("Seek position is out of range.")
    return value


def parse_query(raw: str, volume_step: int = 5) -> Intent:
    text = (raw or "").strip()
    if not text:
        return Intent(kind="dashboard")
    if is_spotify_link(text):
        return Intent(kind="uri", argv=["play-uri", text], link=text, query=text)

    parts = text.split()
    command = parts[0].lower()
    rest = parts[1:]

    if command in {"help", "?"}:
        return Intent(kind="help")
    if command == "open":
        return Intent(kind="open")
    if command == "now":
        return Intent(kind="now")
    if command == "devices":
        return Intent(kind="devices")
    if command == "play":
        return Intent(kind="action", argv=["play"], query="Play")
    if command == "pause":
        return Intent(kind="action", argv=["pause"], query="Pause")
    if command in {"play-pause", "toggle"}:
        return Intent(kind="action", argv=["play-pause"], query="Play or pause")
    if command == "next":
        return Intent(kind="action", argv=["next"], query="Next track")
    if command in {"prev", "previous"}:
        return Intent(kind="action", argv=["previous"], query="Previous track")
    if command == "like":
        return Intent(kind="action", argv=["like"], query="Like or unlike")
    if command == "mute":
        return Intent(kind="action", argv=["mute"], query="Mute")
    if command == "shuffle":
        if not rest:
            return Intent(kind="action", argv=["shuffle"], query="Toggle shuffle")
        state = rest[0].lower()
        if state not in _SHUFFLE:
            raise InvalidArgument("Shuffle accepts on or off.")
        return Intent(kind="action", argv=["shuffle", state], query=f"Shuffle {state}")
    if command == "repeat":
        if not rest:
            return Intent(kind="action", argv=["repeat"], query="Toggle repeat")
        mode = rest[0].lower()
        if mode not in _REPEAT:
            raise InvalidArgument("Repeat accepts off, context, or track.")
        return Intent(kind="action", argv=["repeat", mode], query=f"Repeat {mode}")
    if command == "volume":
        if not rest:
            raise InvalidArgument(
                "Usage: sf volume <0-100>, sf volume up, or sf volume down."
            )
        head = rest[0].lower()
        if head in {"up", "+"}:
            return Intent(
                kind="action",
                argv=["volume-up", str(volume_step)],
                query=f"Volume up {volume_step}",
            )
        if head in {"down", "-"}:
            return Intent(
                kind="action",
                argv=["volume-down", str(volume_step)],
                query=f"Volume down {volume_step}",
            )
        value = _volume(head)
        return Intent(
            kind="action", argv=["volume", str(value)], query=f"Volume {value}"
        )
    if command == "seek":
        if not rest:
            raise InvalidArgument("Usage: sf seek <seconds> or sf seek -<seconds>.")
        value = _seconds(rest[0])
        if value < 0:
            return Intent(
                kind="action", argv=["seek", "--", str(value)], query=f"Seek {value}s"
            )
        return Intent(kind="action", argv=["seek", str(value)], query=f"Seek +{value}s")
    if command in {"seek-to", "seekto"}:
        if not rest:
            raise InvalidArgument("Usage: sf seek-to <seconds>.")
        value = _seconds(rest[0])
        if value < 0:
            raise InvalidArgument("seek-to needs a position of 0 seconds or more.")
        return Intent(
            kind="action", argv=["seek-to", str(value)], query=f"Seek to {value}s"
        )
    if command == "device":
        if not rest:
            return Intent(kind="devices")
        return Intent(kind="transfer", argv=["transfer", rest[0]], query=rest[0])
    if command == "search":
        if not rest:
            raise InvalidArgument("Usage: sf search <words>.")
        phrase = " ".join(rest)
        return Intent(kind="search", argv=["play-search", *rest], query=phrase)
    if command in {"artist", "album", "playlist"}:
        if not rest:
            raise InvalidArgument(f"Usage: sf {command} <name>.")
        phrase = " ".join(rest)
        return Intent(
            kind="search",
            argv=["play-search", "--kind", command, *rest],
            query=phrase,
        )
    if command in {"uri", "play-uri"}:
        if not rest or not is_spotify_link(rest[0]):
            raise InvalidArgument("Usage: sf uri <spotify-uri-or-url>.")
        return Intent(
            kind="uri", argv=["play-uri", rest[0]], link=rest[0], query=rest[0]
        )

    return Intent(
        kind="help",
        message=f"Unknown command '{command}'. Type sf help.",
    )
