# Impulse Arena mods

Mods for Impulse Arena, and the list of approved mods the game offers for download.

| Path | What it is |
|---|---|
| `manifest.json` | The list the game reads. Written by `tools/manifest.py`, never by hand |
| `manifest/<id>.json` | One file for each approved mod, ours or someone else's |
| `mods/<id>/` | Our own mods' source |
| `tools/build.py` | Builds a mod into a folder the game loads and a zip to release |
| `TODO.md` | What is still to do |

## Status

In clients with GitHub downloads, open MODS and select INSTALL on a missing official mod. The client reads the [raw manifest](https://raw.githubusercontent.com/Impulse-Arena/Mods/main/manifest.json), checks the release ZIP against its size and SHA-256 and enables the installed mod. Existing installations stay in place. Automatic updates and third-party downloads are still planned.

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

`"withdrawn": "reason"` on a version, or on the whole entry, takes it out of use and tells players why.
