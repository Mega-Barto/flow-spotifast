# -*- coding: utf-8 -*-


import os
from pathlib import Path

from dotenv import load_dotenv

setting_pyfile = Path(__file__).resolve()
pludir = setting_pyfile.parent
basedir = pludir.parent

dotenv_path = basedir / ".env"
if dotenv_path.exists():
    load_dotenv(dotenv_path)


# The default value can work, if no user config.
CONFIG = os.getenv("CONFIG", "default config")
LOCAL = os.getenv("local", "en_US")


# the information of package
__package_name__ = "Flow Spotifast"
__version__ = "0.1.0"
__short_description__ = "Control Spotifast from Flow Launcher"
GITHUB_USERNAME = "Mega-Barto"


readme_path = basedir / "README.md"
try:
    __long_description__ = open(readme_path, "r", encoding="utf-8").read()
except Exception:
    __long_description__ = __short_description__


# extensions
TRANSLATIONS_PATH = basedir / "plugin/translations"

# plugin.json
PLUGIN_ID = "bfe00c95-7f1d-4900-9f73-83a7cf6f20d6"
ICON_PATH = "assets/favicon.ico"
PLUGIN_AUTHOR = "Juan Alejandro Pérez Bermúdez"
PLUGIN_ACTION_KEYWORD = "sf"
PLUGIN_PROGRAM_LANG = "python"
PLUGIN_EXECUTE_FILENAME = "main.py"
PLUGIN_ZIP_NAME = f"Flow-Spotifast-{__version__}.zip"
PLUGIN_URL = f"https://github.com/{GITHUB_USERNAME}/flow-spotifast"
PLUGIN_URL_SOURCE_CODE = f"{PLUGIN_URL}/tree/main"
PLUGIN_URL_DOWNLOAD = (
    f"{PLUGIN_URL}/releases/download/v{__version__}/{PLUGIN_ZIP_NAME}"
)
