# To do

The aim: Gun Game, and mods like it, are made with nothing but what the game offers every modder. When a mod needs something, the game gets a general feature for it, never a special case. The design is in the game's `docs/MOD-MANIFEST.md`.

The game reads the raw manifest and offers missing official mods in MODS. See `MAINTAINING.md` for installation from source.

## Done

- Scripts can take over scoring and the end of a match, keep a score for each player, name scoreboard columns and know every gun (S1, S2, S3, S5). Gun Game's ladder is `mods/gungame/rules/gungame`, played by `tests/` (climbing, winner, bots, teams, joining late, falls, time up, the nuke, settings).
- `gungame` is no mode or name in the game any more (S9), and its nine guns and all their effects are in the mod (G1, G2).
- A mod can bring its own page in MODS. Gun Game's sets the frags a gun, falls, and which guns are on the ladder.
- Legacy has the first soldiers and Midway V1. The game ships neither.

## Open

- [ ] **G3. Sixteen guns a match.** The limit covers the game's and all mods' together. Gun Game with the game's four uses fifteen. Decide whether to raise it before other weapon mods arrive.
- [ ] Run `tools/build-range-map.py` again once the guns are settled. The range was last written before the newest guns were added, and a new run changes it.

## Getting mods to players

- [x] **D1. The repository's address.** Set `repository` in each file in `manifest/`, and give the game the manifest's address.
- [ ] **D2. One release command:** raise the version, build, check, publish to GitHub Releases, then update the manifest.
- [x] **D3. The game reads the manifest.** Keep the last good copy, ask only for changes, and carry on without a connection.
- [ ] **D4. Keep multiple versions side by side.** The client can already download, verify, install and enable a missing official mod.
- [ ] **D5. Joining takes the server's version**, from the manifest when it is listed and from the host when not.
- [ ] **D6. Updates between matches**, for players and servers, with the note shown in MODS.
- [ ] **D7. Labels and warnings:** official, community, Workshop, unreviewed link, own folder.
- [ ] **D8. Withdrawn mods** are switched off, with the reason.
- [ ] **D9. Approved authors' updates arrive by themselves:** a scheduled job finds new releases, checks the zip and lists them. It holds back mods that change owner, turn mature or ask for new script commands.
- [ ] **D10. Workshop publishing for mods,** once the game has its own App ID.

## So that others can do this

- [ ] A starter mod to copy: one rule, one gun, one map.
- [ ] Building without the game's source: the cooker and packing tools shipped with the game or as a download.
- [ ] The tutorial, written from Gun Game: make it, try it, publish it, update it, require it on a server.
- [ ] Prove it with a second, different mod that needs no new game code.

## Order

D1 to D6 once the repository has an address, then the tutorial.

- [ ] Publish Quake Test Conversions 0.2.0 once the main game supports its map components, including ImpulseArena.Hurt. The listed 0.1.0 release uses the earlier maps.

## Legacy 2.1.0

Midway V1 as it first looked, with everyone a first soldier on that map alone. The source is here; players still have 2.0.0.

- [ ] Wait for a game release that has "Original props and Legacy Midway" in it. Older games refuse the new map.
- [ ] In `manifest/legacy.json` set `category` to `maps` and `about` to: "Where Impulse Arena began: Midway V1, the first map made for the game, as it first looked. Everyone who plays it is one of the first two soldiers, for that match only."
- [ ] Update 2.0.0 to 2.1.0 in a released game, on a profile that has Legacy on, and check a normal map before and after.
- [ ] Publish 2.1.0 with `python tools/release.py publish legacy`.
- [ ] Drop `mods/legacy/tools/settle-models.py` once the engine has LIB-12.
