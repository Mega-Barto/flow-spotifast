# -*- coding: utf-8 -*-

import json

import pytest

from plugin.errors import ParseError
from plugin.models import parse_devices, parse_now_playing

RAW = (
    "playing\tKarma Police\tRadiohead\tOK Computer\t45000\t261000\t40\t"
    "off\toff\thttps://example.test/art.jpg\tyes\tThis computer\textra"
)


def test_now_playing_keeps_documented_fields_and_ignores_new_ones():
    snapshot = parse_now_playing(RAW)
    assert snapshot.state == "playing"
    assert snapshot.title == "Karma Police"
    assert snapshot.artists == "Radiohead"
    assert snapshot.album == "OK Computer"
    assert snapshot.position_ms == 45000
    assert snapshot.duration_ms == 261000
    assert snapshot.volume == 40
    assert snapshot.shuffle == "off"
    assert snapshot.repeat == "off"
    assert snapshot.art_url == "https://example.test/art.jpg"
    assert snapshot.saved == "yes"
    assert snapshot.device == "This computer"
    assert snapshot.is_active


def test_now_playing_without_tabs_is_idle():
    snapshot = parse_now_playing("Nothing playing")
    assert snapshot.state == "idle"
    assert snapshot.is_active is False


def test_devices_json_marks_the_active_device():
    raw = json.dumps(
        [
            {"id": "a", "name": "Phone", "kind": "speaker", "active": False},
            {"id": "b", "name": "This computer", "kind": "computer", "active": True},
        ]
    )
    devices = parse_devices(raw)
    assert [device.id for device in devices] == ["a", "b"]
    assert devices[1].active is True


def test_empty_devices_payload():
    assert parse_devices("") == []
    assert parse_devices("[]") == []


def test_malformed_devices_raise():
    with pytest.raises(Exception):
        parse_devices("{")


def test_controller_wraps_malformed_devices():
    from plugin.controller import _devices_from

    with pytest.raises(ParseError):
        _devices_from("{")
