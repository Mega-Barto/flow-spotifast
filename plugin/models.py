# -*- coding: utf-8 -*-

from dataclasses import dataclass


@dataclass(frozen=True)
class NowPlaying:
    state: str
    title: str
    artists: str
    album: str
    position_ms: int
    duration_ms: int
    volume: int
    shuffle: str
    repeat: str
    art_url: str
    saved: str
    device: str

    @property
    def is_active(self) -> bool:
        return self.state in {"playing", "paused"}


@dataclass(frozen=True)
class Device:
    id: str
    name: str
    kind: str
    active: bool


def _int_field(value: str) -> int:
    try:
        return int(float(value))
    except (TypeError, ValueError):
        return 0


def parse_now_playing(raw: str) -> NowPlaying:
    text = (raw or "").strip()
    if not text or "\t" not in text:
        return NowPlaying(
            state="idle",
            title="",
            artists="",
            album="",
            position_ms=0,
            duration_ms=0,
            volume=0,
            shuffle="",
            repeat="",
            art_url="",
            saved="",
            device="",
        )

    parts = text.splitlines()[0].split("\t")
    while len(parts) < 12:
        parts.append("")

    return NowPlaying(
        state=parts[0],
        title=parts[1],
        artists=parts[2],
        album=parts[3],
        position_ms=_int_field(parts[4]),
        duration_ms=_int_field(parts[5]),
        volume=_int_field(parts[6]),
        shuffle=parts[7],
        repeat=parts[8],
        art_url=parts[9],
        saved=parts[10],
        device=parts[11],
    )


def parse_devices(raw: str) -> list[Device]:
    import json

    text = (raw or "").strip()
    if not text:
        return []

    data = json.loads(text)
    if isinstance(data, dict):
        data = data.get("devices", [])
    if not isinstance(data, list):
        raise ValueError("devices payload is not a list")

    devices: list[Device] = []
    for item in data:
        if not isinstance(item, dict):
            continue
        device_id = str(item.get("id") or "")
        if not device_id:
            continue
        devices.append(
            Device(
                id=device_id,
                name=str(item.get("name") or device_id),
                kind=str(item.get("kind") or ""),
                active=bool(item.get("active")),
            )
        )
    return devices
