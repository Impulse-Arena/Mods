# Making a mod

A mod is a folder in the game's `community/mods/`, named by its `id`, with a `mod.json` and whatever it adds. The game notices changes while you are in its menus.

## What you can make today

| You want to add | You need |
|---|---|
| A mutator that changes numbers such as gravity or speed | A text editor. Copy [`examples/heavyboots`](../examples/heavyboots) |
| A translation | A text editor: `lang/<code>.json` |
| Sounds, music or an announcer | Your recordings, in `sfx/`, `music/` or `announcer/` |
| Guns | Models and `weapons.json`. Read [Gun Game's](../mods/gungame/weapons.json) |
| Maps | The Arena Editor, a program of its own beside the game. It makes the `.rivetpak` |
| A script for your own map, in Luau | The Arena Editor and a text editor: [see below](#a-script-for-your-map) |
| A rule in Luau that plays on any map | Not possible with the game alone yet: [see below](#rules-for-any-map) |

## A script for your map

A map can carry a script with rules of its own: zones, scores, things to carry, doors, bots, messages. The Arena Editor packs it with the map.

- [**Luau API**](API.md) has every command and callback, and how to set up an editor that suggests them as you type.
- [`luau/`](../luau) has what you copy into your map's folder, with a small script to start from.

## Rules for any map

The game runs a rule only from a packed `.rivetpak`, and the tool that packs one is not published yet. The commands and callbacks are the ones in the [Luau API](API.md). You can read how rules are written in [Gun Game's rules](../mods/gungame/rules). If you have an idea for one, [open an issue](https://github.com/Impulse-Arena/Mods/issues).

## mod.json

```json
{
  "id": "mymod",
  "title": "My Mod",
  "version": "1.0.0",
  "author": "You",
  "about": "One or two sentences on what it does.",
  "api": 1,
  "category": "arenas",
  "default": false
}
```

| Field | What it is |
|---|---|
| `id` | The folder's name: up to 32 of `a-z 0-9 _ -`. It never changes |
| `title`, `author` | Up to 40 characters each |
| `about` | Up to 300 characters |
| `version` | Three numbers. Raise it with every release |
| `api` | Always `1` for now |
| `minGameVersion` | Optional minimum game version, for example `"0.1.0"`. Use only when the mod needs features from that version |
| `minGameBuild` | Optional minimum game build number, for example `157`. Builds increase even when the version stays the same |
| `category` | `arenas` (game modes and mutators), `maps`, `skins`, `audio`, `textures`, `localisation` or `other` |
| `default` | Whether it is on when first installed by hand |
| `local` | `true` when it changes only the player's own screen or sound. Others in the match then do not need it |
| `requires` | Mods it needs: `[{ "id": "gungame", "version": "1.1" }]` |
| `licences` | Other people's work in it: `[{ "title": "...", "author": "...", "licence": "...", "source": "https://..." }]` |

The minimums are independent: when both are supplied, both must be satisfied. Newer packaged games check them when loading the mod and report an unmet requirement. Development builds have no stamped version or build, so cannot compare them. Older game builds do not understand these fields and cannot enforce them. The catalogue does not filter releases by these fields before download. Leave them out if you do not know the minimum; a minimum is not a promise that every later game version is compatible.

## A mutator

`modifiers.json` lists the mutators your mod adds. Each number in `set` multiplies the game's own.

```json
{
  "modifiers": [
    { "id": "heavyboots", "title": "HEAVY BOOTS", "hint": "TWICE THE PULL, SHORTER JUMPS",
      "set": { "gravity": 2, "jumpSpeed": 0.9 },
      "amount": { "of": "gravity", "min": 1.25, "max": 3, "label": "GRAVITY" } }
  ]
}
```

- `set` takes `gravity`, `jumpSpeed`, `moveSpeed`, `maxSpeed`, `groundAcceleration`, `respawnSeconds`, `fallRespawnSeconds`, `damage`, `blastCooldown`, `explosionImpulse` and `blastImpulse`. `airJumps` is multiplied too, to at most 3 jumps.
- `amount` is optional. It lets the player step one of those numbers between `min` and `max`.
- `modes` limits it to some modes, such as `["deathmatch", "tdm"]`.
- `excludes` names mutators it cannot be played with, such as `["lowgrav"]`.

Everyone in the match needs the mod. Someone who joins without it is asked whether to download it, once it is in a list.

## A translation

Set `"category": "localisation"`, `"language": "de"` and `"languageName": "Deutsch"` in `mod.json`, and put the lines in `lang/de.json`, with the English as the game draws it first:

```json
{
  "HEALTH": "GESUNDHEIT",
  "{0} WINS": "{0} GEWINNT"
}
```

`{0}` stands for a name or number. A line you leave out stays in English. Players choose the language under **SETTINGS > GAMEPLAY**.

## Files a mod may hold

`.json .rivetpak .luau .obj .mtl .glb .gltf .bin .png .jpg .jpeg .ktx2 .ogg .wav .mp3 .flac .wgsl .csv .md .txt`, at most 256 MiB and 4096 files. A `menu/` folder may also hold `.js`, `.rivetui` and `.rivetstyle` files for the mod's own page. Anything else, programs included, is refused.

## When it does not show up

- `mod.json` must be directly inside `community/mods/<id>/`, not one folder further down.
- The folder's name and the `id` must be the same.
- **MODS** shows a mod it cannot load, with the reason.

## Starting from one of ours

You may copy from the starter mod and [Gun Game](../mods/gungame) into your own mod, under the [licence](../README.md#licence). Give it an `id` and title of its own.

Finished? [Submit it](../CONTRIBUTING.md).
