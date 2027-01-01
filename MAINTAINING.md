# Looking after this repository

For the people who run the list and release the mods whose source is here. To submit a mod of your own, see [CONTRIBUTING.md](CONTRIBUTING.md).

| Path | What it is |
|---|---|
| `manifest.json` | The list the game reads. Written by the tools, never by hand |
| `manifest/<id>.json` | One file for each approved mod, ours or someone else's |
| `mods/<id>/` | Our own mods' source |
| `maps/<id>/` | Standalone map source and release metadata |
| `examples/` | Mods for others to copy. Not in the list |
| `docs/API.md`, `luau/`, `site/` | The Luau API as text, as a starter folder for a map, and as [the site](https://impulse-arena.github.io/Mods/), which GitHub publishes when it changes. Written from the game: run `python tools/creator-api.py --publish <this folder>` there when it changes, never edit them here |
| `tools/submit.py` | What an outside author runs to pack and list a mod |
| `tools/release.py` | Watches files, previews new versions and publishes a named release of ours |
| `tools/build.py` | Builds one of our mods into a folder the game loads and a zip to release |
| `TODO.md` | What is still to do |

Building our mods needs a checkout of the game beside this one, or `--game <folder>`.

## Releasing the Arena Editor

The editor is a separate Windows application, not a mod or a catalogue entry. Build it in the private game checkout with `scripts/build-editor.ps1` (or the game's packaged build with `-Editor`), with checks enabled. Use a clean, reviewed game revision and record the game and engine revisions and compatible game build in release notes. The standalone editor script stamps the latest recorded game build even when built from newer source; make sure the stamp accurately identifies the tested game before release. Test the resulting editor with that packaged game, including New Map, validation and Play.

ZIP the entire resulting `build/ImpulseArenaEditor/` directory, preserving its executables, `data`, README and `licences`. Do not redistribute only the launcher. Some third-party licences require source archives in `licences`; retain everything the packaging script supplies and review licence obligations before distribution. The game and editor source remain in the private checkout; the generated archive is not committed here.

Use a tag such as `editor-v0.1.0-build-123`, release title `Impulse Arena Editor v0.1.0 - Build 123`, ZIP `ImpulseArenaEditor-v0.1.0-build-123-win64.zip` and matching `.zip.sha256` file. Include compatibility, installation, and changes in the notes. Sign the binaries with a trusted Windows code-signing certificate if available, and verify the uploaded archive and checksum. Use a draft for review, then publish. Do not use the mod release tool or add the executable to `manifest.json`: downloadable mods prohibit executables. GitHub's automatically generated source archives contain this public Mods repository at the tag, not the private game/editor source. Publishing an executable still exposes it to inspection and reverse engineering.

After publishing a new editor release, update its links in the game checkout's `tools/creator_site.py` and `docs/CREATOR-MAPS.md`, regenerate this site with `python tools/creator-api.py --publish <Mods folder>`, and update the link in this repository's README.

## Reviewing a submission

1. The check on the pull request is green, and it changes only its own `manifest/<id>.json` and `manifest.json`.
2. The repository belongs to the author. Merging approves that repository for that mod.
3. Install it from the pull request's list. Host its `manifest.json` by its raw address on the author's branch and add that under **SOURCES** in the game. The download is then checked as a player's is.
4. Play it, alone and with a second player when it changes a match. Look at its credits and licences.
5. Merge. The list reaches players within about five minutes.

`"withdrawn": "reason"` on a version, or on the whole entry, hides it from new installations. Existing files are kept.

## Licences

Our own work is under the [MIT licence](LICENSE). When you add someone else's file, record its author, source and licence in a `NOTICE.md` beside it, and update the table in the [README](README.md#licence).

## Install from source

```
python tools/build.py gungame legacy --install
```

Add `--into <folder>` to install it in a packaged game as well. Gun Game starts switched on when the game is next started. If the game was already running, switch it on in MODS. Legacy starts off.

`python tools/test.py gungame` builds a mod and plays its `tests/`. A mod is tested here, never by the game: Legacy's check its map, its two soldiers and their pieces, and the Quake maps' walk into their walls.

## A mod's source folder

`mods/<id>/` holds `mod.json` and whatever the mod adds: `modifiers.json`, `weapons.json`, `guns/`, `sfx/`, `shaders/`, `menu/` (its own page in MODS), `rules/<rule>/` (scripts) and `maps/<map>/` (scenes). Rules and maps are cooked by the game's own tools. `mod.json` can list `licences` (`title`, `author`, `licence`, `source` and `file`, a text file of the mod's own), and a map can hold `CREDITS.txt`, `LICENCE.txt` and `rights.json`: the game shows them all under LICENCES in MODS and beside the map. A mod's `tools/` folder makes its content and is not released. The game's `docs/MODS.md` and `docs/CREATOR-API-V1.md` describe what a mod can do.

## Rebuilding and releasing our content

Run these commands from the Mods checkout with Python 3.10 or later. The local game checkout provides the cookers. Pass `--game <folder>` if it is elsewhere.

```powershell
python tools/release.py watch gungame
```

This builds once and rebuilds after edits settle, including changes to maps bundled in the mod. It stages the build before replacing the folder and ZIP under `build/`. Stop with Ctrl+C. Omit the ID to watch every local item present at startup. Restart the watcher after adding an item. Watching never installs, increments a version, publishes, or edits the live catalogue.

### Prepare a release

1. For a mod, raise `version` in `mods/<id>/mod.json`. Bundled maps follow the mod version. For a standalone map, put the scene and its inputs under `maps/<id>/` with `map.rivetscene` and a `release.json` like `{"id":"courtyard","version":"1.0.0","api":1}`. Only the cooked `courtyard.rivetpak` goes in its ZIP.
2. For a new item, first add an approved `manifest/<id>.json` with `repository` set to `Impulse-Arena/Mods`, matching `kind` (`mod` or `map`) and an empty `versions` array. Run `python tools/manifest.py build`. The ID must be unique across both kinds.
3. Stop the watcher before publishing. Run `python tools/release.py preview gungame --note "Updated weapon balance"` with your own ID and note. Omit the ID to find newer versions across all local items. Inspect the ZIP in `build/` and the proposed catalogue in `build/.preview/<id>-v<version>/`. Check the item in the game before publishing.

### Publish one version

Commit and push the source and version change to `main`. Use a clean checkout synced with GitHub and authenticate GitHub CLI with `gh auth login` using an account that can publish releases and push to this repository.

```powershell
python tools/release.py publish gungame --note "Updated weapon balance"
```

The command cooks the item, validates the proposed catalogue, creates the GitHub release tagged at the source commit, and downloads the asset to verify its SHA-256. Only then does it commit and push the item listing and combined manifest. Older entries stay available for rollback. A rerun can reuse a matching published ZIP. It never overwrites a different asset for an existing tag. If the final push fails, inspect the local manifest commit and retry the push after resolving the Git error.

Release titles use the catalogue title and version, for example `Hunting Packs v2.0.0`; tags and assets retain their stable IDs. Before removing a superseded release, remove its version from the catalogue and publish that change first. Removing the release means old clients and hosts cannot download that version, even if they still have a cached listing.

Run `python tools/test_release.py` and `python tools/test_submit.py` for offline tests. GitHub Actions checks the combined manifest and runs those tests on pushes and pull requests.

