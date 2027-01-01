# Impulse Arena mods

Maps and mods for Impulse Arena, including the curated catalogue for creators who publish outside Steam Workshop.

| Path | What it is |
|---|---|
| `manifest.json` | The list the game reads. Written by `tools/manifest.py`, never by hand |
| `manifest/<id>.json` | One file for each approved mod, ours or someone else's |
| `mods/<id>/` | Our own mods' source |
| `maps/<id>/` | Standalone map source and release metadata |
| `tools/release.py` | Watches files, previews new versions and publishes a named release |
| `tools/build.py` | Builds a mod into a folder the game loads and a zip to release |
| `TODO.md` | What is still to do |

## Status

In clients with the content browser, open **MODS → BROWSE**. Choose Steam Workshop, Impulse Arena, a custom catalogue or all enabled sources. Filter by type, installation status and category. A search for a map can also return the mod that includes it. Subscribe to Workshop items through Steam. Choose Install for [catalogue releases](https://raw.githubusercontent.com/Impulse-Arena/Mods/main/manifest.json). The client checks the size and SHA-256 of each ZIP and keeps existing files intact.

### Publishing options

- **Steam Workshop** is the primary route once the game has its own Steam App ID. Use the tag `map` or `mod`. A Workshop item contains `maps/<id>.rivetpak` or `mods/<id>/mod.json` and its files.
- **Impulse Arena** accepts submissions through a pull request here. The author retains the repository and release assets.
- **Independent catalogues** use the same format. Host the generated manifest.json at a public HTTPS URL and share that URL. Players use **MODS → SOURCES → ADD SOURCE**, supply a name and the URL, preview the catalogue and save. A custom listing is never marked official. Disable or remove the source to stop refreshes without deleting installed content.

Use `kind` of `map` for a ZIP containing only `<id>.rivetpak` or `maps/<id>.rivetpak`. A `mod` ZIP has `mod.json` at its root. Both use the existing version fields and a GitHub release ZIP in the named repository. Optional `category` names a mod category. Optional `maps` lists included map IDs and titles for search. Set `workshop` to the numeric item ID when the same content is also published there. See the files in `manifest/` for examples. Run `python tools/manifest.py build` and `python tools/manifest.py check` before publishing the combined list.

For development, install from source into a checkout of the game with

```
python tools/build.py gungame legacy --install
```

Add `--into <folder>` to install it in a packaged game as well. Gun Game starts switched on when the game is next started; if the game was already running, switch it on in MODS. Legacy starts off.

## Our mods

| Mod | What it is |
|---|---|
| `gungame` | Gun Game and Bounty, eleven guns, The Lineup and the Shooting Range. The example for everything a mod can do |
| `legacy` | Where the game began: Midway V1 as it first looked. Everyone on that map is one of the first two soldiers, for that match only. Only for the player who has it: the map brings all it needs to whoever joins |
| `quaketestconversions` | Two openly licensed Quake-family maps made with the Arena Editor's importer: Torture Pit (BSD 3-clause) and Fuse (GPL 3 or later) |

`python tools/test.py gungame` builds a mod and plays its `tests/`. A mod is tested here, never by the game: Legacy's are `python tools/test.py legacy`, and check its map, its two soldiers and their pieces.

## A mod's folder

`mods/<id>/` holds `mod.json` and whatever the mod adds: `modifiers.json`, `weapons.json`, `guns/`, `sfx/`, `shaders/`, `menu/` (its own page in MODS), `rules/<rule>/` (scripts) and `maps/<map>/` (scenes). Rules and maps are cooked by the game's own tools, so building needs a checkout of Impulse Arena beside this one, or `--game <folder>`. `mod.json` can list `licences` (`title`, `author`, `licence`, `source` and `file`, a text file of the mod's own), and a map can hold `CREDITS.txt`, `LICENCE.txt` and `rights.json`: the game shows them all under LICENCES in MODS and beside the map. A mod's `tools/` folder makes its content and is not released. The game's `docs/MODS.md` and `docs/CREATOR-API-V1.md` describe what a mod can do.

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

Run `python tools/test_release.py` for offline tests. GitHub Actions checks the combined manifest and runs those tests on pushes and pull requests.

## Adding someone else's mod

The author publishes a zip on a GitHub release of their own repository and opens a pull request here adding `manifest/<id>.json`. We play it and merge, which approves that mod from that repository. The checks refuse a download from anywhere else.

`"withdrawn": "reason"` on a version, or on the whole entry, hides it from new installations. Existing files are retained.
