# CLI samples

These samples match the Spotifast command-line contract documented at
https://spotifast.rocks/using-spotifast/ and the `now-playing` / `devices`
formatters in Spotifast `src/entrypoint.rs`.

`now-playing --raw` is tab-separated:

```
state, title, artists, album, position_ms, duration_ms, volume, shuffle, repeat, art_url, saved, device
```

New fields are appended. `saved` is `yes`, `no`, or `unknown`.

`devices --raw` is a JSON array of objects with `id`, `name`, `kind`, and `active`.

The sample files in this folder are the contract used by the unit tests.

On this machine Spotifast is installed at `%LOCALAPPDATA%\Programs\Fastpotify\spotifast.exe` (the Start menu shortcut is named Spotifast). Captured on 2026-11-30 with exit code 0 and empty stderr:

- `live-now-playing.raw.txt` — `now-playing --raw`
- `live-devices.raw.txt` and `live-devices-retry.raw.txt` — `devices --raw` (the retry is the same list; an earlier call in the same session returned `[]`)

`now-playing.raw.tsv` and `devices.raw.json` are smaller documentary samples with an extra now-playing column, so tests also cover field growth. These live files are recordings of CLI output, not a claim that every plugin command was clicked inside Flow Launcher.
