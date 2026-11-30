# -*- coding: utf-8 -*-

import os
import shutil
from pathlib import Path

from plugin.errors import ExecutableNotFound


def candidate_paths() -> list[Path]:
    """Windows locations where the installer or a portable zip may live."""
    candidates: list[Path] = []
    local = os.environ.get("LOCALAPPDATA")
    if local:
        root = Path(local)
        candidates.extend(
            [
                root / "Programs" / "spotifast" / "spotifast.exe",
                root / "Programs" / "Spotifast" / "spotifast.exe",
                root / "Programs" / "Fastpotify" / "spotifast.exe",
                root / "spotifast" / "spotifast.exe",
                root / "Spotifast" / "spotifast.exe",
            ]
        )
    for env_name in ("PROGRAMFILES", "PROGRAMFILES(X86)"):
        program_root = os.environ.get(env_name)
        if program_root:
            root = Path(program_root)
            candidates.extend(
                [
                    root / "Spotifast" / "spotifast.exe",
                    root / "spotifast" / "spotifast.exe",
                ]
            )
    return candidates


def discover_executable(override: str = "") -> str:
    """Resolve the Spotifast executable. Never uses the shell."""
    if override:
        path = Path(override)
        if path.is_file():
            return str(path)
        raise ExecutableNotFound(
            f"Spotifast was not found at the configured path: {override}"
        )

    on_path = shutil.which("spotifast")
    if on_path:
        return on_path

    for candidate in candidate_paths():
        if candidate.is_file():
            return str(candidate)

    raise ExecutableNotFound(
        "Spotifast was not found. Set the executable path in the plugin settings."
    )
