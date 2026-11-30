# -*- coding: utf-8 -*-

from pathlib import Path

from plugin.models import parse_devices, parse_now_playing

FIXTURES = Path(__file__).parent / "fixtures"


def test_documented_and_live_now_playing_samples():
    documented = (FIXTURES / "now-playing.raw.tsv").read_text(encoding="utf-8")
    live = (FIXTURES / "live-now-playing.raw.txt").read_text(encoding="utf-8")
    for sample in (documented, live):
        snapshot = parse_now_playing(sample)
        assert snapshot.title
        assert (
            snapshot.duration_ms > snapshot.position_ms
            or snapshot.duration_ms == 0
            or snapshot.position_ms >= 0
        )
        assert snapshot.saved in {"yes", "no", "unknown", ""}


def test_live_devices_sample():
    raw = (FIXTURES / "live-devices-retry.raw.txt").read_text(encoding="utf-8")
    devices = parse_devices(raw)
    assert devices
    assert devices[0].id
    assert devices[0].name
