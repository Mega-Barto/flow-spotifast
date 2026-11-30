# -*- coding: utf-8 -*-

from plugin.discovery import candidate_paths, discover_executable
from plugin.errors import ExecutableNotFound
import pytest


def test_override_path_must_exist(tmp_path):
    exe = tmp_path / "spotifast.exe"
    exe.write_text("", encoding="utf-8")
    assert discover_executable(str(exe)) == str(exe)


def test_missing_override_is_an_error(tmp_path):
    with pytest.raises(ExecutableNotFound):
        discover_executable(str(tmp_path / "missing.exe"))


def test_path_lookup(monkeypatch):
    monkeypatch.setattr("plugin.discovery.shutil.which", lambda name: "C:/bin/spotifast.exe")
    assert discover_executable("") == "C:/bin/spotifast.exe"


def test_windows_candidate(monkeypatch, tmp_path):
    exe = tmp_path / "spotifast.exe"
    exe.write_text("", encoding="utf-8")
    monkeypatch.setattr("plugin.discovery.shutil.which", lambda name: None)
    monkeypatch.setattr("plugin.discovery.candidate_paths", lambda: [exe])
    assert discover_executable("") == str(exe)


def test_fastpotify_install_folder_is_detected(monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA", r"C:\Users\me\AppData\Local")
    found = [str(path) for path in candidate_paths()]
    assert any(path.endswith("Programs\\Fastpotify\\spotifast.exe") for path in found)


def test_nothing_found(monkeypatch):
    monkeypatch.setattr("plugin.discovery.shutil.which", lambda name: None)
    monkeypatch.setattr("plugin.discovery.candidate_paths", lambda: [])
    with pytest.raises(ExecutableNotFound):
        discover_executable("")
