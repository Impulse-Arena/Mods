# Impulse Arena mods

Maps and mods for Impulse Arena, including the curated catalogue for creators who publish outside Steam Workshop.

| Path | What it is |
|---|---|
| `manifest.json` | The list the game reads. Written by `tools/manifest.py`, never by hand |
| `manifest/<id>.json` | One file for each approved mod, ours or someone else's |
| `mods/<id>/` | Our own mods' source |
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
| `legacy` | Where the game began: the first two soldiers and Midway V1. Only for the player who has it: nobody else ever needs it |
| `quaketestconversions` | Two openly licensed Quake-family maps made with the Arena Editor's importer: Torture Pit (BSD 3-clause) and Fuse (GPL 3 or later) |

`python tools/test.py gungame` builds a mod and plays its `tests/`.

## A mod's folder

`mods/<id>/` holds `mod.json` and whatever the mod adds: `modifiers.json`, `weapons.json`, `guns/`, `sfx/`, `shaders/`, `menu/` (its own page in MODS), `rules/<rule>/` (scripts) and `maps/<map>/` (scenes). Rules and maps are cooked by the game's own tools, so building needs a checkout of Impulse Arena beside this one, or `--game <folder>`. `mod.json` can list `licences` (`title`, `author`, `licence`, `source` and `file`, a text file of the mod's own), and a map can hold `CREDITS.txt`, `LICENCE.txt` and `rights.json`: the game shows them all under LICENCES in MODS and beside the map. A mod's `tools/` folder makes its content and is not released. The game's `docs/MODS.md` and `docs/CREATOR-API-V1.md` describe what a mod can do.

## Releasing one of ours

1. Raise `version` in the mod's `mod.json`.
2. `python tools/build.py <id>`. The same source always gives the same zip.
3. `python tools/manifest.py add <id> --note "What changed"`.
4. Create the GitHub release `<id>-v<version>` with the zip, and only then push the manifest, so the list never names a file that is not there.

## Adding someone else's mod

The author publishes a zip on a GitHub release of their own repository and opens a pull request here adding `manifest/<id>.json`. We play it and merge, which approves that mod from that repository. The checks refuse a download from anywhere else.

`"withdrawn": "reason"` on a version, or on the whole entry, hides it from new installations. Existing files are retained.
