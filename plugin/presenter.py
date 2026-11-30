# -*- coding: utf-8 -*-

from plugin.extensions import _l
from plugin.models import Device, NowPlaying
from plugin.settings import ICON_PATH


def _result(
    title: str,
    subtitle: str,
    method: str = "",
    parameters: list | None = None,
    icon: str = "",
    context: dict | None = None,
) -> dict:
    item = {
        "Title": title,
        "SubTitle": subtitle,
        "IcoPath": icon or ICON_PATH,
    }
    if method:
        item["JsonRPCAction"] = {"method": method, "parameters": parameters or []}
    if context is not None:
        item["ContextData"] = context
    return item


def _clock(ms: int) -> str:
    seconds = max(ms, 0) // 1000
    return f"{seconds // 60}:{seconds % 60:02d}"


def action_result(title: str, subtitle: str, argv: list[str], link: str = "") -> dict:
    return _result(
        title,
        subtitle,
        method="run_cli",
        parameters=[*argv],
        context={"link": link} if link else None,
    )


def now_playing_result(snapshot: NowPlaying) -> dict:
    if not snapshot.is_active:
        title = _l("Nothing playing")
        subtitle = _l("Choose a playback action below")
    else:
        mark = "▶" if snapshot.state == "playing" else "⏸"
        title = f"{mark} {snapshot.title}"
        bits = [snapshot.artists]
        if snapshot.album:
            bits.append(snapshot.album)
        bits.append(f"{_clock(snapshot.position_ms)} / {_clock(snapshot.duration_ms)}")
        if snapshot.device:
            bits.append(snapshot.device)
        subtitle = " — ".join(bit for bit in bits if bit)
    icon = snapshot.art_url if snapshot.art_url.startswith("http") else ICON_PATH
    return _result(title, subtitle, icon=icon, context={"menu": "now"})


def status_line(snapshot: NowPlaying) -> str:
    liked = {"yes": _l("liked"), "no": _l("not liked")}.get(
        snapshot.saved, _l("like status unknown")
    )
    shuffle = snapshot.shuffle or "?"
    repeat = snapshot.repeat or "?"
    return _l("Volume {volume} · shuffle {shuffle} · repeat {repeat} · {liked}").format(
        volume=snapshot.volume,
        shuffle=shuffle,
        repeat=repeat,
        liked=liked,
    )


def dashboard_actions(step: int) -> list[dict]:
    return [
        action_result(_l("Play / Pause"), _l("Toggle playback"), ["play-pause"]),
        action_result(_l("Next"), _l("Skip to the next track"), ["next"]),
        action_result(_l("Previous"), _l("Return to the previous track"), ["previous"]),
        action_result(
            _l("Volume up"),
            _l("Increase volume by {step}").format(step=step),
            ["volume-up", str(step)],
        ),
        action_result(
            _l("Volume down"),
            _l("Decrease volume by {step}").format(step=step),
            ["volume-down", str(step)],
        ),
        action_result(_l("Shuffle"), _l("Toggle shuffle"), ["shuffle"]),
        action_result(_l("Repeat"), _l("Toggle repeat"), ["repeat"]),
        action_result(_l("Like"), _l("Save or remove the current track"), ["like"]),
        _result(
            _l("Devices"),
            _l("List Spotify Connect devices"),
            method="Flow.Launcher.ChangeQuery",
            parameters=["sf devices", True],
        ),
        action_result(
            _l("Open Spotifast"), _l("Start or focus Spotifast"), ["__open__"]
        ),
    ]


def device_results(devices: list[Device]) -> list[dict]:
    if not devices:
        return [
            _result(
                _l("No devices yet"),
                _l("Spotifast may still be refreshing. Run sf devices again."),
            )
        ]
    results = []
    for device in devices:
        mark = "* " if device.active else ""
        kind = f" ({device.kind})" if device.kind else ""
        subtitle = (
            _l("Active device") if device.active else _l("Transfer playback here")
        )
        results.append(
            action_result(
                f"{mark}{device.name}{kind}",
                subtitle,
                ["transfer", device.id],
            )
        )
    return results


def help_results(message: str = "") -> list[dict]:
    lines = [
        ("sf", _l("Playback dashboard")),
        ("sf play | pause | next | prev", _l("Transport controls")),
        ("sf now", _l("Current track")),
        ("sf volume 40", _l("Set volume, or volume up / down")),
        ("sf search Radiohead", _l("Play the best matching track")),
        ("sf artist Radiohead", _l("Play the best matching artist")),
        ("sf album OK Computer", _l("Play the best matching album")),
        ("sf playlist Discover Weekly", _l("Play the best matching playlist")),
        ("sf shuffle on", _l("Shuffle on or off")),
        ("sf repeat track", _l("Repeat off, context, or track")),
        ("sf like", _l("Like or unlike the current track")),
        ("sf devices", _l("List devices and transfer playback")),
        ("sf uri spotify:track:…", _l("Play a Spotify URI or open.spotify.com link")),
        ("sf open", _l("Start Spotifast if it is closed")),
    ]
    results = []
    if message:
        results.append(_result(_l("Spotifast"), message))
    results.extend(_result(title, subtitle) for title, subtitle in lines)
    return results


def error_result(message: str, can_open: bool = False) -> list[dict]:
    results = [_result(_l("Spotifast"), message)]
    if can_open:
        results.append(
            action_result(
                _l("Open Spotifast"), _l("Start the Spotifast app"), ["__open__"]
            )
        )
    return results


def context_results() -> list[dict]:
    return [
        action_result(_l("Like"), _l("Save or remove the current track"), ["like"]),
        action_result(_l("Next"), _l("Skip to the next track"), ["next"]),
        action_result(_l("Previous"), _l("Return to the previous track"), ["previous"]),
        action_result(
            _l("Show Spotifast"), _l("Bring the Spotifast window forward"), ["show"]
        ),
    ]
