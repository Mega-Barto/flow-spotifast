# Flow Spotifast

Flow Spotifast is a Flow Launcher plugin that controls the [Spotifast](https://github.com/crmne/spotifast) desktop app through its official command-line interface. The action keyword is `sf`.

Playback needs a running Spotifast session. When a command is confirmed and the app is closed, the plugin can start `spotifast.exe` with no control verb (or with a Spotify link) and retry the command once. That behavior is on by default and can be turned off in settings.

## Install

1. Install [Spotifast](https://spotifast.rocks/download/#windows) and sign in.
2. Install [Flow Launcher](https://www.flowlauncher.com/).
3. Install this plugin:
   - **Plugin store** (after publication): search for *Flow Spotifast* in Flow's plugin manager, or
   - **Release ZIP** (recommended before store listing):

     ```text
     pm install https://github.com/Mega-Barto/flow-spotifast/releases/download/v0.1.1/Flow-Spotifast-0.1.1.zip
     ```

     Release archives include a `lib/` folder with Python dependencies; you do not run `pip` in the plugin directory.

   - **Git checkout (development only)**: clone the repo and run `uv sync` or `pip install -r requirements.txt` in the project root.

## Commands

Type `sf`, then press Enter on a result. Results are actions. The plugin does not change playback while you are still typing, so a query is not run twice by accident.

| Query | Action |
| --- | --- |
| `sf` | Now playing, when Spotifast is open, and playback actions |
| `sf play` / `sf pause` / `sf next` / `sf prev` | Transport |
| `sf now` | Current track |
| `sf volume 40` | Set volume from 0 to 100 |
| `sf volume up` / `sf volume down` | Change volume by the configured step |
| `sf mute` | Mute |
| `sf seek 15` / `sf seek -15` / `sf seek-to 90` | Seek |
| `sf shuffle` / `sf shuffle on` | Toggle or set shuffle |
| `sf repeat` / `sf repeat track` | Toggle or set `off`, `context`, or `track` |
| `sf like` | Save or remove the current track |
| `sf search Radiohead` | Play the best matching track |
| `sf artist Radiohead` | Play the best matching artist |
| `sf album OK Computer` | Play the best matching album |
| `sf playlist Discover Weekly` | Play the best matching playlist |
| `sf uri spotify:track:…` | Play a Spotify URI or `open.spotify.com` link |
| `sf devices` | List devices and transfer playback |
| `sf open` | Start Spotifast if it is closed |

Spotifast's CLI does not return a list of search hits. Search commands play the best match through `play-search`.

The right-click menu on the current track offers like, next, previous, and show.

## Settings

Open the plugin settings in Flow. They are defined in `SettingsTemplate.yaml`.

| Setting | Default | Purpose |
| --- | --- | --- |
| Executable path | empty | Full path to `spotifast.exe`. Empty uses auto-detect. |
| Command timeout | 5 seconds | Limit for one control command |
| Volume step | 5 | Change used by volume up and down |
| Now playing cache | 1500 ms | Reuse the last playback snapshot between queries |
| Launch timeout | 15 seconds | How long to wait after starting Spotifast |
| Launch poll interval | 500 ms | Delay between readiness checks |
| Start when closed | on | Start the app and retry a confirmed command once |
| Search playback | on | Allow search, artist, album, and playlist commands |

Auto-detect checks `PATH`, then common Windows folders. The current installer is found at `%LOCALAPPDATA%\Programs\Fastpotify\spotifast.exe`. Older or portable copies may live under a `Spotifast` folder in `%LOCALAPPDATA%` or Program Files. If none of those match, set the executable path yourself.

## Troubleshooting

| What you see | What to do |
| --- | --- |
| Spotifast was not found | Set the full path to `spotifast.exe` in settings. |
| Spotifast is not running | Confirm **Start when closed**, or run `sf open`. Control verbs cannot start the app by themselves. |
| Started but was not ready | Spotifast is still signing in or the launch timeout is too short. Raise the launch timeout. |
| No devices yet | `devices` refreshes the list and can be empty the first time. Run `sf devices` again. |
| Like status unknown | Spotifast is still loading the saved state. It shows `yes`, `no`, or `unknown`. |
| Search does nothing useful | Search plays one best match. It does not list every hit. |
| Flow reports a Python error on load | Reinstall from the latest [GitHub release ZIP](https://github.com/Mega-Barto/flow-spotifast/releases) (`pm install <UrlDownload>`). For a git clone, run `pip install -r requirements.txt` in the project root. |

A command that Spotifast rejects is shown as the text Spotifast wrote to standard error. The plugin does not use the Spotify Web API.

## Development

Requirements: Python 3.9+, [uv](https://docs.astral.sh/uv/).

```powershell
uv sync
uv run pytest
python test.py "now"
```

`python test.py` prints the JSON result list for a query. It talks to a real Spotifast only when the query reads playback or devices (`now`, an empty query, or `devices`). Commands such as `play` only build the Flow action.

Unit tests mock the process calls. They do not claim that the installed Spotifast app was exercised. Before changing parsers, compare `spotifast now-playing --raw` and `spotifast devices --raw` with `tests/fixtures/`.

## Release

1. Bump `__version__` in `plugin/settings.py`.
2. Push to `main`, then tag and push: `git tag v0.1.0` and `git push origin v0.1.0` (the tag must match the version).

The [Build and Publish](.github/workflows/release.yml) workflow runs unit tests, vendors dependencies into `lib/`, compiles translations, regenerates `plugin.json`, and uploads `Flow-Spotifast-<version>.zip` to GitHub Releases.

Store submission steps (manifest PR, policy checklist) live in [publication/PUBLICATION.md](publication/PUBLICATION.md).
