# -*- coding: utf-8 -*-

import pytest

from plugin.commands_parser import parse_query
from plugin.errors import InvalidArgument


def test_empty_query_is_dashboard():
    assert parse_query("").kind == "dashboard"


def test_transport_commands_build_argv():
    assert parse_query("play").argv == ["play"]
    assert parse_query("pause").argv == ["pause"]
    assert parse_query("toggle").argv == ["play-pause"]
    assert parse_query("next").argv == ["next"]
    assert parse_query("prev").argv == ["previous"]
    assert parse_query("like").argv == ["like"]
    assert parse_query("mute").argv == ["mute"]


def test_volume_seek_and_preferences():
    assert parse_query("volume 40").argv == ["volume", "40"]
    assert parse_query("volume up", volume_step=7).argv == ["volume-up", "7"]
    assert parse_query("volume down", volume_step=7).argv == ["volume-down", "7"]
    assert parse_query("seek 15").argv == ["seek", "15"]
    assert parse_query("seek -15").argv == ["seek", "--", "-15"]
    assert parse_query("seek-to 90").argv == ["seek-to", "90"]
    assert parse_query("shuffle off").argv == ["shuffle", "off"]
    assert parse_query("repeat track").argv == ["repeat", "track"]


def test_search_and_uri_commands():
    search = parse_query("search Karma Police")
    assert search.argv == ["play-search", "Karma", "Police"]
    artist = parse_query("artist Radiohead")
    assert artist.argv == ["play-search", "--kind", "artist", "Radiohead"]
    album = parse_query("album OK Computer")
    assert album.argv[2] == "album"
    playlist = parse_query("playlist Discover Weekly")
    assert playlist.argv[2] == "playlist"
    uri = parse_query("uri spotify:track:abc")
    assert uri.argv == ["play-uri", "spotify:track:abc"]
    assert uri.link == "spotify:track:abc"


def test_direct_spotify_link_and_devices():
    opened = parse_query("https://open.spotify.com/track/abc")
    assert opened.kind == "uri"
    assert parse_query("devices").kind == "devices"
    assert parse_query("device abc").argv == ["transfer", "abc"]
    assert parse_query("open").kind == "open"


def test_invalid_arguments():
    with pytest.raises(InvalidArgument):
        parse_query("volume 140")
    with pytest.raises(InvalidArgument):
        parse_query("repeat everything")
    with pytest.raises(InvalidArgument):
        parse_query("search")
    with pytest.raises(InvalidArgument):
        parse_query("uri not-a-link")
