# To do

The aim: Gun Game, and mods like it, are made with nothing but what the game offers every modder. When a mod needs something, the game gets a general feature for it, never a special case. The design is in the game's `docs/MOD-MANIFEST.md`.

Where it stands, 28 December 2026: Gun Game's files are here and build into a mod. **Its main rule is still inside the game** (`native/src/game/ladder.rs`, `combat.rs`, `rules.rs`, `game.rs`), so the mod's GUN GAME mutator only switches it on.

## 1. What scripts need from the game

What Gun Game already has: `frag`, `death`, `spawn`, `playerJoined` and `playerLeft` events, one gun in hand (`arena.loadout`), fire deaths (`arena.death`), a named winner (`arena.winner`), no weapon pickups (`weaponPickups: false`), unlimited ammunition (`ammoRule: "infinite"`), and "cannot be combined with", which works when only the mod says it.

- [ ] **S1. A script's own win rule.** Today deathmatch ends at the frag limit, and at time up picks whoever has most frags, before a script can say otherwise. A script should be able to take over both: no frag limit, and a `timeUp` event it answers with `arena.winner`. Two mutators that both take over cannot be combined.
  *Also for:* king of the hill, survival, races, juggernaut-style modes.
- [ ] **S2. A score for each player.** `arena.score` counts for sides only, and only in SCRIPTED. A script should set a number for each player that is sent to every client and is there after a reconnect.
  *Also for:* coins, laps, bounties, zones held.
- [ ] **S3. Scoreboard columns.** The client knows Gun Game's columns by its name. A rule should declare its columns, their titles and what the standings sort by, using S2 and the game's own counts.
- [x] **S4. Each player's own line on the HUD.** Already there: `arena.readout` and `arena.message` take a `player`. GUN 7 OF 14, NEXT: SNIPER needs nothing new.
- [ ] **S5. Know the guns.** Scripts are not told which guns exist. `start` should list each gun's id, title, role and power, so a ladder can order itself and pick up guns from other mods.
- [ ] **S6. The nuke.** The built-in rule takes it out altogether. `weaponPickups: false` stops it spawning. Confirm that is enough, on a map with one and with bots.
- [ ] **S7. Bots under a script's loadout.** Confirm they fight as well with one given gun as they do on the built-in ladder, the gauntlet and the rail gun included.
- [ ] **S8. Swapping guns at the moment of a frag.** Events reach scripts on the next step, so the new gun may come a beat later than now. Measure it, and check that the client's prediction does not flicker.
- [ ] **S9. Modes by name.** `gungame` is a built-in mode name in several places, for free-for-all rules, spawns, titles and voting. A mutator on deathmatch needs none of that. Remove it, and turn old links and saved choices into deathmatch with the mutator.

## 2. What guns need from the game

- [ ] **G1. Move nine guns into the mod:** pistol, rifle, shotgun, nail, grenade, lightning, plasma, sniper and BFG. The game keeps the rocket launcher, rail gun, guided nuke and gauntlet. To confirm with the owner: a map that wants a shotgun would then need Gun Game.
- [ ] **G2. Effects as data.** The client's `gunfire.rs`, `shells.rs`, `own.rs` and `main.rs` contain some gun names. Whatever a gun looks, sounds or predicts like has to come from its `weapons.json`.
- [ ] **G3. Sixteen guns a match.** The limit covers the game's and all mods' together. Gun Game with the game's four uses fifteen. Decide whether to raise it before other weapon mods arrive.

## 3. Finish Gun Game

- [ ] Write the ladder as `mods/gungame/rules/gungame/rule.luau`: up a gun for a frag, down one for a suicide or a fall, win on the last gun, furthest up at time up.
- [ ] Play it against the built-in rule: climbing, winner, bots, teams, joining late, reconnecting.
- [ ] Remove the built-in rule, and every mention of Gun Game in the game's code, tests, stock mutators and Blacktide.
- [ ] Move the tests that play Gun Game (the ladder, the Shooting Range and Bounty) from the game to here. Until then they run only where the mod is installed.
- [ ] Run `tools/build-range-map.py` again once the guns are settled. The range was last written before the newest guns were added, and a new run changes it.

## 4. Getting mods to players

- [ ] **D1. The repository's address.** Set `repository` in `manifest/gungame.json`, and give the game the manifest's address.
- [ ] **D2. One release command:** raise the version, build, check, publish to GitHub Releases, then update the manifest.
- [ ] **D3. The game reads the manifest.** Keep the last good copy, ask only for changes, and carry on without a connection.
- [ ] **D4. Download, check and install a version**, several side by side. A mod the player chose to download is switched on.
- [ ] **D5. Joining takes the server's version**, from the manifest when it is listed and from the host when not.
- [ ] **D6. Updates between matches**, for players and servers, with the note shown in MODS.
- [ ] **D7. Labels and warnings:** official, community, Workshop, unreviewed link, own folder.
- [ ] **D8. Withdrawn mods** are switched off, with the reason.
- [ ] **D9. Approved authors' updates arrive by themselves:** a scheduled job finds new releases, checks the zip and lists them. It holds back mods that change owner, turn mature or ask for new script commands.
- [ ] **D10. Workshop publishing for mods,** once the game has its own App ID.

## 5. So that others can do this

- [ ] A starter mod to copy: one rule, one gun, one map.
- [ ] Building without the game's source: the cooker and packing tools shipped with the game or as a download.
- [ ] The tutorial, written from Gun Game: make it, try it, publish it, update it, require it on a server.
- [ ] Prove it with a second, different mod that needs no new game code.

## Order

S1, S2, S3 and S5, then the ladder script and its comparison with the built-in rule, then G1 and G2, then the clean-up in part 3. D1 to D6 can go alongside once the repository has an address.
