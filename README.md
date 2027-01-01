# Impulse Arena mods

Maps and mods for Impulse Arena. This is the list the game shows under **MODS > BROWSE**, and anyone can ask to be on it.

- [Get mods](#get-mods)
- [Make your own](#make-your-own)
- [Get it into the game's list](#get-it-into-the-games-list)
- [Share it without us](#share-it-without-us)
- [Licence](#licence)

## Get mods

In the game, open **MODS > BROWSE**, choose one and press **INSTALL**. The game downloads it from its author's GitHub release, checks that it is exactly the file listed here, and adds it to your mods. For a mod made by someone else, it first asks whether you trust its author. Switch mods on and off in **MODS**.

| Mod | What it is |
|---|---|
| Gun Game | Every frag moves you up a gun. Eleven guns, The Lineup and the Shooting Range |
| Hunting Packs | Bots that play as a team: they call out enemies, share out jobs and answer each other |
| Legacy | Where the game began: the first two soldiers and Midway V1 |
| Quake Test Conversions | Torture Pit and Fuse, two openly licensed Quake-family maps |

To install one by hand, unpack its zip into `community/mods/<id>/` in the game's folder, so that `mod.json` is directly inside. A map is one `.rivetpak` file in `community/maps/`.

## Make your own

### Make a map

The Arena Editor creates and imports maps for the installed game. See the [map creation guide](https://impulse-arena.github.io/Mods/maps.html) and [current editor release](https://github.com/Impulse-Arena/Mods/releases/tag/editor-v0.1.0-build-158). Extract the complete editor ZIP and run `ImpulseArenaEditor.exe`; its companion tools, data and licences must stay beside it. Check the release notes for game compatibility.

For an AI assistant, the [combined map and Luau guide](https://impulse-arena.github.io/Mods/llms-full.txt) describes the workflow and the [component schemas](https://impulse-arena.github.io/Mods/map-schemas.json) specify supported map fields.

### Make a mod

A mod is a folder with a `mod.json` that says what it is, and whatever it adds beside it. The quickest start is the one in [`examples/heavyboots`](examples/heavyboots): two small text files that add a mutator.

1. Copy `examples/heavyboots` to `community/mods/mymod` in the game's folder.
2. In `mod.json`, change `id` to `mymod` and fill in the title, author and description. The `id` must match the folder's name. In `modifiers.json`, give the mutator an `id` and title of its own.
3. Start the game, switch the mod on in **MODS**, and pick your mutator under **MUTATORS** when you set up a match.

[Making a mod](docs/MAKING-MODS.md) says what else a mod can hold, with examples to read, and what you can and cannot make today.

### Script a map

A map can have rules of its own, written in Luau. **[Browse the Luau API](https://impulse-arena.github.io/Mods/)**: every command and callback, with examples and search.

- **With an AI assistant.** [How to have one write the script](https://impulse-arena.github.io/Mods/assistant.html). It needs to read the API first: [everything in one file](https://impulse-arena.github.io/Mods/llms-full.txt).
- **Yourself.** The [`luau`](luau) folder has what to put in your map's folder, with suggestions as you type in Visual Studio Code. [Set up your editor](https://impulse-arena.github.io/Mods/#set-up-your-editor) says how.

## Get it into the game's list

You keep your mod in your own GitHub repository. This list only points at your release, so you stay its owner.

1. **Tell us about it.** Open a [mod submission issue](https://github.com/Impulse-Arena/Mods/issues/new?template=submit-mod.yml). Do this first if you would like an opinion before you finish it.
2. **Fork this repository** and clone your fork.
3. **Pack and list it.** With Python 3.10 or later, from your fork:

   ```
   python tools/submit.py path/to/mymod --repository you/mymod --note "First release"
   ```

   This makes the zip and writes your entry, `manifest/mymod.json`. It uploads nothing.
4. **Publish the zip** as a release on your own repository, under the tag the command prints.
5. **Open a pull request** here with the changed `manifest/mymod.json` and `manifest.json`, and link your issue.

We play it, and merging the pull request puts it in the game for everyone. [CONTRIBUTING.md](CONTRIBUTING.md) has each step in full, what we look for, and how to release an update.

## Share it without us

- **Your own list.** Host a `manifest.json` in this format at any public HTTPS address. Players add it under **SOURCES** in **MODS** and get your mods and updates from you.
- **A zip.** Players can unpack it into `community/mods` themselves.
- **Steam Workshop** will be another way once the game has its own Steam page.

## Something wrong?

For a mod in the list, open an issue on its author's repository. For Gun Game, Hunting Packs, Legacy, Quake Test Conversions or the list itself, [open one here](https://github.com/Impulse-Arena/Mods/issues).

## Licence

You may copy, change and share what we made here, Gun Game included, and use it in your own mods. It is under the [MIT licence](LICENSE): keep its notice with what you copy. Other people's work keeps the licence they gave it.

| What | Licence |
|---|---|
| The tools, examples and guides, and our own work in Gun Game, Hunting Packs and Legacy | [MIT](LICENSE), unless a notice beside the files says otherwise |
| Gun Game's guns, targets and sounds, by us, Kenney and others | [CC0](https://creativecommons.org/publicdomain/zero/1.0/). Sources are in the notices for the [guns](mods/gungame/guns/NOTICE.md), [targets](mods/gungame/maps/range/NOTICE.md) and [sounds](mods/gungame/sfx/NOTICE.md) |
| Legacy's soldiers, from a pack by Casti_131 | [CC0](mods/legacy/maps/midway/characters/NOTICE.txt) |
| Torture Pit, by ZungryWare, from LibreQuake | [BSD 3-clause](mods/quaketestconversions/maps/torture-pit/LICENCE.txt) |
| Fuse, by Ferdinand 'cityy' List, from Xonotic | [GPL 3 or later](mods/quaketestconversions/maps/fuse/LICENCE.txt) |

Mods by other authors live in their own repositories, under the licence each author chose. The game itself, and the Impulse Arena name and logo, are not covered.

Looking after this repository? See [MAINTAINING.md](MAINTAINING.md).
