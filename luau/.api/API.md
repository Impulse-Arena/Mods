<!-- Written by tools/creator-api.py in the game's repository. Changes made here are lost. -->
# Luau API

Every command a script can give and every callback it can hear, for map and rule scripts. This is API version 1.

- [Set up your editor](#set-up-your-editor)
- [How a script works](#how-a-script-works)
- Commands: [the match](#the-match), [players](#players), [guns and power-ups](#guns-and-power-ups), [on screen and in the ears](#on-screen-and-in-the-ears), [things a script makes](#things-a-script-makes), [things the map places](#things-the-map-places), [vehicles](#vehicles), [bots](#bots), [shelters and the button](#shelters-and-the-button)
- [Callbacks](#callbacks)
- [Shapes](#shapes)

## Set up your editor

In the Arena Editor's first window, choose your map and press **SCRIPT**. It puts the script in the map's settings, puts everything you need in the map's folder, and opens it in [Visual Studio Code](https://code.visualstudio.com), or shows the folder if you do not have that. Press it again at any time to open the script. Build 156 and older have no SCRIPT button: see below.

Visual Studio Code suggests commands and fields as you type, shows their help and marks mistakes, once it has the extension **Luau Language Server** (`JohnnyMorganz.luau-lsp`), which it offers the first time. Any other text editor works too.

| In the map's folder | What it is |
|---|---|
| `main.luau` | Your script |
| `arena.luau` | The commands, with their help. Do not change it |
| `AGENTS.md`, `CLAUDE.md` | Instructions for an AI assistant: [how to write one that way](https://impulse-arena.github.io/Mods/assistant.html) |
| `.api` | This reference, and `test.cmd`, which plays the map for a few seconds with bots and says what the script did wrong |
| `.vscode` | Settings for Visual Studio Code |

The game packs everything in a map's folder except `AGENTS.md`, `CLAUDE.md`, `DESIGN.md` and what starts with a point.

Keep the script open beside the Arena Editor, and press F5 there to play the map with the script as last saved. The button sets `"mode": false`, which means the script adds to the modes the map has. Make it `true` in the map's `script` setting if the script is a game of its own, to be played as SCRIPTED.

### Set it up by hand

1. Copy what is in the [`luau`](https://github.com/Impulse-Arena/Mods/tree/main/luau) folder into your map's folder.
2. Close the map in the Arena Editor and open its `map.rivetscene` in a text editor. Find the component `ImpulseArena.Map` and add the script to its `properties`:

   ```json
   "script": { "file": "main.luau", "modules": { "arena": "arena.luau" }, "mode": false, "uses": ["arena.zone", "arena.label", "arena.scoring", "arena.score", "arena.message", "arena.readout"] }
   ```

Scripts work in maps today. A rule that plays on any map has to be packed with a tool that is not published yet: see [Making a mod](MAKING-MODS.md).

## How a script works

```luau
--!strict
local arena = require("arena")
local rules = {}

function rules.start(e: arena.Start)
	arena.zone({id = "goal", min = {-2, 0, -2}, max = {2, 3, 2}})
end

function rules.zone(e: arena.Zone)
	if e.zone == "goal" then
		arena.message({text = e.name .. " IS HOME", seconds = 4})
	end
end

return rules
```

- **A script returns a table of callbacks.** The game calls the ones you have.
- **`arena.zone({...})` and `rivet.emit("arena.zone", {...})` are the same.** The module only adds help in your editor. Without it, use `rivet.emit`.
- **A script asks for the commands it uses** in the `uses` list of its `script` setting. The Arena Editor adds the ones your files call as `arena.zone(...)`. Write in the ones you give with `rivet.emit`. With build 156 and older, write in all of them. One that was not asked for stops the script.
- **Commands are done after your callback ends**, in order. They give nothing back. See what became of them in the next `tick`.
- **A mistake stops the script**, and the match goes on without it. If the game refuses a command, the feed says so. The server's log has every error.
- **Numbers outside a range are brought to its nearest end**, unless the table says it is an error.
- **Everyone in a match shares one script**, which runs on the server. Nothing a script keeps outlives the match.
- **No value is `rivet.null`, not `nil`**, in the few fields that say so. Write `if p.gun ~= rivet.null then`.
- **Waiting:** `task.wait(seconds)`, `task.delay(seconds, callback, ...)` and `task.cancel(id)`. Only inside a callback.
- **`print`, files and the network are not there.** To see a value while you work, show it with `arena.readout`.

A script may use 16 MB of memory, give 512 commands in one callback, and take 20 milliseconds of a step together with the match's other scripts. One that keeps going over its time is stopped.

## The match

The clock, the score and who wins. SCRIPTED is the mode a map's own script runs as a game of its own.

### `arena.timer`

Sets how much time is left. Only in SCRIPTED; other modes ignore it.

```luau
arena.timer({seconds = 120})
```

| Field | Type | |
|---|---|---|
| `seconds` | `number` | **Required.** Time left from now. 1 to 3600, or an error. |

### `arena.scoring`

Your script keeps each player's score from here on. Turns the frag and score limits off and puts your heading on the standings. In DEATHMATCH, TEAM DEATHMATCH and SCRIPTED; an error in other modes, with one life a round, in an infection, and for a second script.

```luau
arena.scoring({title = "LAPS"})
```

| Field | Type | |
|---|---|---|
| `title` | `string` | **Required.** The heading of the score's column. Shown in capitals. Up to 12 characters. |

### `arena.score`

Changes a score. With `team`, adds to that side's score, in SCRIPTED only. With `player`, changes that player's own score, which needs `arena.scoring` first and stays between 0 and 30000.

```luau
arena.score({team = 1, points = 3})
arena.score({player = 1, points = 1})
arena.score({player = 1, total = 5})
```

| Field | Type | |
|---|---|---|
| `team` | `number` | 0 or 1. |
| `player` | `number` | Whose score, in place of a side's. |
| `points` | `number` | How many to add, a whole number. Less than 0 takes away. At most 100 at a time for a side. Default: 1. |
| `total` | `number` | With `player`: the new score, in place of `points`. |

### `arena.win`

Ends a SCRIPTED match with a side as the winner. Other modes ignore it: use `arena.winner`.

```luau
arena.win({team = 0})
```

| Field | Type | |
|---|---|---|
| `team` | `number` | **Required.** 0 or 1. |

### `arena.winner`

Ends the match in any mode. Give `player` or `team`, one of them. In a team mode a player's whole side wins. Does nothing once there is a winner.

```luau
arena.winner({player = 1})
arena.winner({team = 1})
```

| Field | Type | |
|---|---|---|
| `player` | `number` | Who won. |
| `team` | `number` | Which side won, from 0. |

### `arena.reset`

A new round: takes away boulders, forgets who is in which zone and respawns everyone playing. Scores, zones, items, targets and teleporters stay as they are, and `start` is not called again.

```luau
arena.reset()
```

### `arena.ring`

A ring that hurts whoever is outside it. A radius of 0 takes it away.

```luau
arena.ring({radius = 60, centre = {0, 0, 0}, to = 10, seconds = 90, damage = 15})
arena.ring({radius = 0})
```

| Field | Type | |
|---|---|---|
| `radius` | `number` | **Required.** Metres. 0 to 2000. |
| `centre` | `Point` | Its middle. Default: the middle of the map. |
| `to` | `number` | The radius it closes or opens to. 0 to 2000. Default: stays as it is. |
| `seconds` | `number` | How long that takes. 0 to 3600. Default: 0. |
| `damage` | `number` | Points a second outside it. 0 to 200. Default: 10. |

## Players

`player` is an id from a callback. People have positive ids and bots negative ones. An id is only good while that player is in the match, and the next person to join can be given it. Sides count from 0 (BLUE) and 1 (RED).

### `arena.setTeam`

Moves a player to another side where they stand. They drop a flag they carry.

```luau
arena.setTeam({player = 1, team = 1})
```

| Field | Type | |
|---|---|---|
| `player` | `number` | **Required.** Who. |
| `team` | `number` | **Required.** A side this match has, from 0. |

### `arena.stats`

Changes how fast, heavy and tough players are. Name a player or a side; with neither, everybody in the match. For a side it also holds for whoever joins it later.

```luau
arena.stats({team = 1, speed = 1.25, health = 200})
arena.stats({player = 1, gravity = 0.5})
```

| Field | Type | |
|---|---|---|
| `player` | `number` | One player. |
| `team` | `number` | A whole side. |
| `speed` | `number` | Times the usual speed. At once. 0.2 to 3. |
| `gravity` | `number` | Times the usual weight. At once. 0.1 to 3. |
| `health` | `number` | What they spawn with, a whole number. From their next spawn. 1 to 500. |

### `arena.respawn`

Holds a player out of the match, or lets them back in.

```luau
arena.respawn({player = 1, allowed = false})
arena.respawn({player = 1, allowed = true, seconds = 3})
```

| Field | Type | |
|---|---|---|
| `player` | `number` | **Required.** Who. |
| `allowed` | `boolean` | `false` keeps them out until you allow it again. Default: true. |
| `seconds` | `number` | For somebody dead now: how long until they are back. Ignored with one life a round. 0 to 60. |

### `arena.freeze`

Freezes a player where they stand, or frees them.

```luau
arena.freeze({player = 1, on = true})
```

| Field | Type | |
|---|---|---|
| `player` | `number` | **Required.** Who. |
| `on` | `boolean` | **Required.** Anything but `true` frees them. |

### `arena.mark`

Gives a player a glow everyone can see, for a leader, a target or a bounty.

```luau
arena.mark({player = 1, on = true})
```

| Field | Type | |
|---|---|---|
| `player` | `number` | **Required.** Who. |
| `on` | `boolean` | **Required.** Anything but `true` takes it off. |

### `arena.place`

Puts a living player somewhere and stops them, with no effect shown.

```luau
arena.place({player = 1, at = {13, 5, 14}})
```

| Field | Type | |
|---|---|---|
| `player` | `number` | **Required.** Who. |
| `at` | `Point` | **Required.** Where their feet go. Nothing checks that there is room. |

### `arena.teleport`

Teleports a living player, with the effect at both ends. Kills an enemy standing there. An error for somebody in a vehicle.

```luau
arena.teleport({player = 1, to = {3, 5, 4}, yaw = 90, speed = 8})
```

| Field | Type | |
|---|---|---|
| `player` | `number` | **Required.** Who. |
| `to` | `Point` | **Required.** Where their feet go. Nothing checks that there is room. |
| `yaw` | `number` | Which way they face, in degrees. Default: the way they look. |
| `speed` | `number` | Metres a second they come out with, the way they face. 0 to 30. Default: 0. |

### `arena.push`

Throws a player. Does nothing to somebody in a vehicle.

```luau
arena.push({player = 1, velocity = {0, 12, 0}})
arena.push({player = 1, velocity = {4, 0, 0}, add = true, by = 2})
```

| Field | Type | |
|---|---|---|
| `player` | `number` | **Required.** Who. |
| `velocity` | `Point` | **Required.** Metres a second, 60 at most. |
| `add` | `boolean` | Adds to the speed they have. Otherwise it takes its place. Default: false. |
| `by` | `number` | Who has the credit if the fall kills them. |

### `arena.hurt`

Takes health as any hit does: shields, mutators and the `damage` callback have their say.

```luau
arena.hurt({player = 1, amount = 20, by = 2, how = "mined"})
```

| Field | Type | |
|---|---|---|
| `player` | `number` | **Required.** Who. |
| `amount` | `number` | **Required.** Points. 1 to 1000, or an error. |
| `by` | `number` | Who has the credit. The match's rules on hurting your own side then apply. |
| `how` | `string` | The word in the feed, such as "mined". Up to 40 characters. Default: hurt. |

### `arena.heal`

Gives health, armour or both. Whoever already has more than `cap` keeps it.

```luau
arena.heal({player = 1, health = 25, armour = 10, cap = 150})
```

| Field | Type | |
|---|---|---|
| `player` | `number` | **Required.** Who. |
| `health` | `number` | Points of health. Give this or `armour`, or both. 0 to 500. Default: 0. |
| `armour` | `number` | Points of armour. 0 to 500. Default: 0. |
| `cap` | `number` | The most either is filled to. 1 to 500. Default: 100. |

### `arena.kill`

Kills a player whatever shield they have.

```luau
arena.kill({player = 1, by = 2, how = "flattened", respawn = 3, velocity = {0, 10, 0}, gib = true})
```

| Field | Type | |
|---|---|---|
| `player` | `number` | **Required.** Who. |
| `by` | `number` | Who has the credit. |
| `how` | `string` | The words in the feed. Up to 40 characters. Default: killed, or was taken with nobody to credit. |
| `respawn` | `number` | Seconds until they are back. 0 is the match's own. 0 to 60, or an error. Default: 0. |
| `velocity` | `Point` | How the body flies, metres a second, 60 at most. |
| `gib` | `boolean` | The body bursts. Default: false. |

### `arena.blast`

An explosion that hurts and throws everyone it can see: most in the middle, nothing at `radius`.

```luau
arena.blast({at = {0, 300, 0}, radius = 6, damage = 90, push = 2, by = 2, how = "mined", quiet = true})
```

| Field | Type | |
|---|---|---|
| `at` | `Point` | **Required.** Where. |
| `radius` | `number` | Metres. 0.5 to 40. Default: 5. |
| `damage` | `number` | Points in the middle. 0 to 1000. Default: 80. |
| `push` | `number` | How hard it throws. 0 to 5. Default: 1. |
| `by` | `number` | Who has the credit. The match's rules on hurting your own side then apply. |
| `how` | `string` | The word in the feed. Up to 40 characters. Default: blasted. |
| `quiet` | `boolean` | Leaves out the explosion's picture and sound. Default: false. |

### `arena.damage`

Only inside `damage`: changes how much the hit takes. Ignored anywhere else.

```luau
arena.damage({amount = 0})
```

| Field | Type | |
|---|---|---|
| `amount` | `number` | 0 stops the hit. 0 to 100000. Default: as it was. |

### `arena.death`

Only inside `death`: chooses how the death looks. Ignored anywhere else.

```luau
arena.death({kind = "burn", burst = false})
```

| Field | Type | |
|---|---|---|
| `kind` | `"shot"` `"explosion"` `"behead"` `"void"` `"fire"` `"vehicle"` `"fall"` `"outofbounds"` `"burn"` `"crushed"` `"drowned"` `"impale"` | **Required.** What it looks like. |
| `burst` | `boolean` | Whether the body bursts. Default: as it was. |

## Guns and power-ups

Guns go by the `id` in the `guns` list that `start` brings, those of mods included.

### `arena.loadout`

Says which guns players may have and which they spawn with. Name a player or a side; with neither, everybody in the match. For a side it also holds for whoever joins it later.

```luau
arena.loadout({team = 1, guns = {"rocket"}})
arena.loadout({player = 1, guns = {"rocket", "rifle"}, start = {"rocket", "rifle"}})
```

| Field | Type | |
|---|---|---|
| `player` | `number` | One player. |
| `team` | `number` | A whole side. |
| `guns` | `{string}` | **Required.** The guns they may have. An empty list leaves them none. |
| `start` | `string \| {string}` | A list: the guns they spawn with. One name: the gun in hand, if it is one they hold. Default: the first gun. |

### `arena.give`

Adds guns to those a player has.

```luau
arena.give({player = 1, guns = {"rifle"}, start = "rifle"})
```

| Field | Type | |
|---|---|---|
| `player` | `number` | **Required.** Who. |
| `guns` | `{string}` | **Required.** The guns to add. |
| `start` | `string` | The one to have in hand. |

### `arena.powerup`

Gives a living player a power-up. Your own gift does not call `powerup`.

```luau
arena.powerup({player = 1, kind = "haste", seconds = 10, strength = 1.5})
arena.powerup({player = 1, kind = "haste", seconds = 0})
```

| Field | Type | |
|---|---|---|
| `player` | `number` | **Required.** Who. |
| `kind` | `"haste"` `"jump-boots"` `"gravity"` `"overcharge"` `"quad"` `"double"` `"berserk"` `"regeneration"` `"vampire"` `"invulnerability"` `"invisibility"` `"teleporter"` | **Required.** Which. |
| `seconds` | `number` | How long. 0 takes it off. 0 to 250, or an error. Default: the power-up's own. |
| `strength` | `number` | How strong, such as 2 for twice the speed. 0 to 12, or an error. Default: the power-up's own. |

### `arena.spawnWeapon`

Puts a gun on the map to pick up. 32 on a map at most, its own included. An error in modes with no gun pickups.

```luau
arena.spawnWeapon({gun = "rifle", at = {3, 1, 4}, respawn = 30})
arena.spawnWeapon({gun = "rifle", at = {3, 1, 6}, amount = 12, max = 40, initialDelay = 2, triggerId = "vault", vehiclePickup = true})
```

| Field | Type | |
|---|---|---|
| `gun` | `string` | **Required.** Which gun. |
| `at` | `Point` | **Required.** Where. |
| `respawn` | `number` | Seconds until it is back after somebody took it. 0 to 3600, or an error. Default: 20. |
| `initialDelay` | `number` | Seconds before it is first there. 0 to 3600, or an error. Default: 0. |
| `amount` | `number` | Rounds in it, a whole number. 1 to 32767, or an error. Default: the gun's own. |
| `max` | `number` | The most rounds it fills the gun to: 0 is the gun's own, -1 is no limit. Default: 0. |
| `triggerId` | `string` | Hides it until `arena.setEnabled` with kind "pickup" and this id. Up to 64 characters. |
| `vehiclePickup` | `boolean` | Somebody in a vehicle can take it too. Default: false. |

## On screen and in the ears

Words go through the game's translations as whole lines, so keep a sentence in one piece.

### `arena.message`

A banner in the middle of the screen. For everyone, or give `player` or `team`, not both. Empty text clears it.

```luau
arena.message({text = "FIND THE EXIT", seconds = 4})
arena.message({text = "YOU ARE IT", player = 1})
arena.message({text = "DEFEND THE CORE", team = 0})
```

| Field | Type | |
|---|---|---|
| `text` | `string` | What it says. Up to 120 characters. |
| `seconds` | `number` | How long it stays. 0.5 to 30. Default: 3. |
| `player` | `number` | Only this person. A bot is an error. |
| `team` | `number` | Only this side. |

### `arena.readout`

Text at the lower left that stays until you change it. For everyone, or give `player` or `team`, not both. Empty text clears it.

```luau
arena.readout({text = "KEYS 2 / 3\nDOOR LOCKED"})
arena.readout({text = "LAP 2", player = 1})
arena.readout({text = "DEFEND", team = 0})
```

| Field | Type | |
|---|---|---|
| `text` | `string` | Two lines at most, with \n between them. Up to 160 characters. |
| `player` | `number` | Only this person. A bot is an error. |
| `team` | `number` | Only this side. |

### `arena.status`

One line under the score, for everyone. No text clears it.

```luau
arena.status({text = "GATE OPENS IN {n}", seconds = 30})
```

| Field | Type | |
|---|---|---|
| `text` | `string` | `{n}` in it counts the seconds down. Up to 90 characters. |
| `seconds` | `number` | Where the countdown starts. The line stays after 0. 0 to 3600. Default: 0. |

### `arena.alert`

A large warning for everyone, with advice under it. No title clears it.

```luau
arena.alert({title = "FLOOD IN {n}", seconds = 20, advice = "GET TO HIGH GROUND", sheltered = "STAY INSIDE", exposed = "FIND A SHELTER"})
```

| Field | Type | |
|---|---|---|
| `title` | `string` | `{n}` in it counts the seconds down. Up to 60 characters. |
| `seconds` | `number` | Where the countdown starts. 0 to 3600. Default: 0. |
| `advice` | `string` | A line for everyone. Up to 130 characters. |
| `sheltered` | `string` | The line for people in an open shelter. Up to 130 characters. |
| `exposed` | `string` | The line for everyone else. Up to 130 characters. |

### `arena.say`

A line in the feed.

```luau
arena.say({text = "The vault is open"})
```

| Field | Type | |
|---|---|---|
| `text` | `string` | **Required.** What it says. Up to 120 characters. |

### `arena.label`

Words that float at a place in the world. 64 at once; more are ignored. Using an id again changes that one.

```luau
arena.label({id = "exit", at = {0, 3, 10}, text = "EXIT"})
```

| Field | Type | |
|---|---|---|
| `id` | `string` | **Required.** Your name for it. Up to 32 characters. |
| `at` | `Point` | **Required.** Where. |
| `text` | `string` | **Required.** What it says. Up to 40 characters. |

### `arena.removeLabel`

Takes a label away.

```luau
arena.removeLabel({id = "exit"})
```

| Field | Type | |
|---|---|---|
| `id` | `string` | **Required.** Its id. Up to 32 characters. |

### `arena.sound`

Plays a sound once for everyone.

```luau
arena.sound({name = "siren"})
arena.sound({name = "sfx/bell.ogg", at = {0, 4, 0}, volume = 2})
```

| Field | Type | |
|---|---|---|
| `name` | `string` | **Required.** One of the game's cues, such as "alarm", "siren" or "count3", or a .ogg or .wav your map or mod carries. Up to 120 characters. |
| `at` | `Point` | Where it comes from. Default: everywhere. |
| `volume` | `number` | How loud. 0 to 4. Default: 1. |

### `arena.effect`

Shows an effect once. It hurts nobody: use `arena.blast` for that.

```luau
arena.effect({kind = "sparks", at = {0, 2, 0}, size = 2})
arena.effect({kind = "nuke", at = {0, 1, 0}, size = 60, shake = 1})
```

| Field | Type | |
|---|---|---|
| `kind` | `"explosion"` `"nuke"` `"steam"` `"smoke"` `"sparks"` `"embers"` `"fire"` `"dust"` `"drips"` `"snow"` | **Required.** Which. |
| `at` | `Point` | **Required.** Where. |
| `size` | `number` | 1 to 200 for an explosion or a nuke, 30 if left out. 0.1 to 10 for the others, 1 if left out. |
| `shake` | `number` | A nuke's only: how hard it shakes the view. Left out, it goes by distance. 0 to 4. |

### `arena.highlight`

Puts a moment of yours forward for Play of the Game.

```luau
arena.highlight({player = 1, title = "VAULT OPENED", points = 200, at = {0, 2, 0}, replace = true})
```

| Field | Type | |
|---|---|---|
| `player` | `number` | **Required.** Whose play it is. |
| `title` | `string` | **Required.** What it is called. Shown in capitals. Up to 32 characters. |
| `points` | `number` | **Required.** How good it was, a whole number. More is likelier to be chosen. 1 to 1000, or an error. |
| `at` | `Point` | Where it happened. Default: where they are. |
| `replace` | `boolean` | Counts in place of what the game would give the play. Otherwise it is added. Default: false. |

### `arena.shot`

Tells the Play of the Game camera what to look at. Nobody's view changes during the match.

```luau
arena.shot({at = {0, 2, 0}, radius = 20, seconds = 3, speed = 10})
```

| Field | Type | |
|---|---|---|
| `at` | `Point` | **Required.** The middle of what to show. |
| `radius` | `number` | **Required.** How much to show, in metres. 0.5 to 200, or an error. |
| `seconds` | `number` | **Required.** For how long. 0.2 to 10, or an error. |
| `speed` | `number` | How fast what it shows spreads, metres a second. 0 to 200, or an error. Default: 0. |

## Things a script makes

Each has an `id` of your own, up to 64 characters. Making one again under the same id replaces it. It belongs to the script that made it: give `shared=true` to let other scripts change it.

### `arena.zone`

A box that calls `zone` when a living player comes in and `zoneExit` when they leave. Nobody sees it. 32 at most. Give `min` and `max`, or `volume`.

```luau
arena.zone({id = "goal", min = {-2, 0, -2}, max = {2, 3, 2}})
arena.zone({id = "room", volume = "bunker1", shared = true})
```

| Field | Type | |
|---|---|---|
| `id` | `string` | **Required.** Your name for it, which the callbacks say. Up to 64 characters. |
| `min` | `Point` | The corner with the smallest x, y and z. |
| `max` | `Point` | The corner with the largest. |
| `volume` | `string` | The name of a Volume placed in the Arena Editor, or a shelter's room from `start`. |
| `shared` | `boolean` | Other scripts may change it. Default: false. |

### `arena.removeZone`

Takes a zone away. `zoneExit` is not called.

```luau
arena.removeZone({id = "goal"})
```

| Field | Type | |
|---|---|---|
| `id` | `string` | **Required.** Its id. One that is not there is no error. Up to 64 characters. |

### `arena.item`

A thing to pick up and carry. 16 at most. `pickup`, `drop` and `itemLost` tell you what becomes of it.

```luau
arena.item({id = "core", at = {0, 3, 0}, model = "models/core.glb", size = 0.8, colour = {0.2, 0.8, 1}})
arena.item({id = "aid", at = {2, 3, 0}, appearance = "mega", takes = false, shared = true})
```

| Field | Type | |
|---|---|---|
| `id` | `string` | **Required.** Your name for it. Up to 64 characters. |
| `at` | `Point` | **Required.** Where. |
| `model` | `string` | A .obj or .glb of your map or mod. Give this or `appearance`, not both. Up to 128 characters. |
| `appearance` | `"health"` `"medium"` `"mega"` `"plate"` `"plates"` `"heavy-plates"` `"helmet"` `"shield"` `"shield-hollow"` `"shield-inset"` `"shield-split"` `"shield-chevron"` `"shield-chevrons"` `"shield-solid"` `"invisibility"` `"quad"` `"double"` `"haste"` `"regeneration"` `"vampire"` `"jump-boots"` `"berserk"` `"invulnerability"` `"ammo"` `"overcharge"` `"gravity"` `"teleporter"` `"football"` | The look of one of the game's own pickups. "football" is a real Nuclear Football: it rolls, is blasted about and cannot be carried. |
| `size` | `number` | Metres across. 0.1 to 3. Default: 0.6. |
| `colour` | `Colour` | Each part 0 to 4. Default: orange. |
| `takes` | `boolean` | Whoever touches it picks it up. With `false` only `arena.carry` does. Default: true. |
| `shared` | `boolean` | Other scripts may change it. Default: false. |

### `arena.carry`

Has a player carry an item. They drop it when they die. `pickup` is not called.

```luau
arena.carry({id = "core", player = 1})
```

| Field | Type | |
|---|---|---|
| `id` | `string` | **Required.** The item. Up to 64 characters. |
| `player` | `number` | **Required.** Who. |

### `arena.drop`

Takes an item from whoever carries it. They cannot pick it up again for a second.

```luau
arena.drop({id = "core", at = {0, 4, 0}, velocity = {0, 5, 3}})
```

| Field | Type | |
|---|---|---|
| `id` | `string` | **Required.** The item. Up to 64 characters. |
| `at` | `Point` | Where it falls from. Default: where it is. |
| `velocity` | `Point` | How it is thrown, metres a second, 40 at most. Default: it falls. |

### `arena.removeItem`

Takes an item away. Nothing is called.

```luau
arena.removeItem({id = "core"})
```

| Field | Type | |
|---|---|---|
| `id` | `string` | **Required.** Its id. One that is not there is no error. Up to 64 characters. |

### `arena.target`

Something to shoot. `targetHit` tells you who hit it. 64 at most.

```luau
arena.target({id = "lane1", at = {0, 2, -20}, size = 1.5, yaw = 90, sway = 4, speed = 1, rest = 2, post = false})
arena.target({id = "duck", at = {2, 2, -20}, model = "models/duck.glb", shared = true})
```

| Field | Type | |
|---|---|---|
| `id` | `string` | **Required.** Your name for it. Up to 64 characters. |
| `at` | `Point` | **Required.** Its middle. |
| `model` | `string` | A .obj or .glb of your map or mod. Up to 128 characters. Default: a practice target. |
| `size` | `number` | Metres across. 0.2 to 10. Default: 3. |
| `yaw` | `number` | Which way it faces, in degrees. Default: 0. |
| `sway` | `number` | How far it moves to each side along x, in metres. 0 to 30. Default: 0. |
| `speed` | `number` | How fast it moves. 0 to 20. Default: 0.8. |
| `rest` | `number` | Seconds it is down after a hit. 0 to 60. Default: 1.6. |
| `post` | `boolean` | Stands on a post. Default: true. |
| `shared` | `boolean` | Other scripts may change it. Default: false. |

### `arena.removeTarget`

Takes a target away.

```luau
arena.removeTarget({id = "lane1"})
```

| Field | Type | |
|---|---|---|
| `id` | `string` | **Required.** Its id. One that is not there is no error. Up to 64 characters. |

### `arena.rock`

A boulder that rolls and kills whoever it runs over. 32 at most. It is gone after two minutes or below the map, which calls `rockGone`.

```luau
arena.rock({id = "boulder", at = {0, 60, 0}, radius = 1.5, velocity = {0, 0, 8}, shared = true})
```

| Field | Type | |
|---|---|---|
| `id` | `string` | **Required.** Your name for it. Up to 64 characters. |
| `at` | `Point` | **Required.** Where. |
| `radius` | `number` | **Required.** Metres. 0.3 to 4, or an error. |
| `velocity` | `Point` | Metres a second, 40 at most. Default: still. |
| `shared` | `boolean` | Other scripts may change it. Default: false. |

### `arena.removeRock`

Takes a boulder away. `rockGone` is not called.

```luau
arena.removeRock({id = "boulder"})
```

| Field | Type | |
|---|---|---|
| `id` | `string` | **Required.** Its id. One that is not there is no error. Up to 64 characters. |

### `arena.cloth`

A banner, a curtain, or a cape a player wears. 32 at most. For the eye only: it stops no shot and no player. To change one, hang it again under its id.

```luau
arena.cloth({id = "banner", at = {0, 6, -20}, yaw = 90, width = 2, height = 3, hang = "corners", texture = "textures/banner.png", wind = {2, 0, 0}, weight = 0.3, stiffness = 0.1, shared = true})
arena.cloth({id = "cape", player = 1, at = {0, 1.3, 0.25}, width = 0.6, height = 1, colour = {0.6, 0.05, 0.1}})
arena.cloth({id = "sail", at = {0, 8, -20}, model = "models/sail.obj"})
```

| Field | Type | |
|---|---|---|
| `id` | `string` | **Required.** Your name for it. Up to 64 characters. |
| `at` | `Point` | **Required.** The middle of the sheet. With `player`, metres from their feet the way they face: x right, y up, z behind, 5 at most. |
| `player` | `number` | Who wears it. They do not see their own in first person. |
| `yaw` | `number` | Which way it faces, in degrees. Default: 0. |
| `width` | `number` | Metres. 0.2 to 12. Default: 1. |
| `height` | `number` | Metres. 0.2 to 12. Default: 1. |
| `hang` | `"top"` `"side"` `"corners"` `"spread"` | Where it is held. Default: top. |
| `texture` | `string` | A .png, .jpg or .ktx2 stretched once over it. Up to 128 characters. |
| `model` | `string` | An .obj to use as the cloth, at its own size. Up to 128 characters. |
| `colour` | `Colour` | Each part 0 to 4. Default: white. |
| `wind` | `Point` | Metres a second, 40 at most. Default: none. |
| `weight` | `number` | Heavier hangs straighter. 0.05 to 2. Default: 0.2. |
| `stiffness` | `number` | 0 is silk, 1 is a board. 0 to 1. Default: 0. |
| `shared` | `boolean` | Other scripts may change it. Default: false. |

### `arena.removeCloth`

Takes a cloth down.

```luau
arena.removeCloth({id = "banner"})
```

| Field | Type | |
|---|---|---|
| `id` | `string` | **Required.** Its id. One that is not there is no error. Up to 64 characters. |

### `arena.attach`

Puts a model on a player's body: a hat, a crown, a backpack. 8 on one player and 128 in all. For the eye only: it cannot be hit. Gone when they leave. Needs a game newer than build 156.

```luau
arena.attach({id = "crown", player = 1, to = "head", model = "models/crown.glb"})
arena.attach({id = "pack", player = 1, to = "back", model = "models/pack.obj", at = {0, -0.1, 0}, turn = {0, 180, 0}, scale = 0.8, colour = {1, 0.5, 0.2}, shared = true})
```

| Field | Type | |
|---|---|---|
| `id` | `string` | **Required.** Your name for it. Up to 64 characters. |
| `player` | `number` | **Required.** Who wears it, bots too. |
| `to` | `"head"` `"chest"` `"back"` `"hips"` `"leftShoulder"` `"rightShoulder"` `"leftHand"` `"rightHand"` | **Required.** Where. The model's origin goes there, on every fighter. |
| `model` | `string` | **Required.** A .glb or .obj of your map or mod, made facing -Z. Up to 128 characters. |
| `at` | `Point` | Metres from it, by the body: x right, y up, z behind. 1 at most. Default: on the place. |
| `turn` | `Point` | Degrees: pitch, yaw, roll. Default: none. |
| `scale` | `number` | Times its own size. 0.01 to 20. Default: 1. |
| `colour` | `Colour` | Multiplies the model's own, each part 0 to 4. Default: white. |
| `shared` | `boolean` | Other scripts may change it. Default: false. |

### `arena.detach`

Takes a model off a player. Needs a game newer than build 156.

```luau
arena.detach({id = "crown"})
```

| Field | Type | |
|---|---|---|
| `id` | `string` | **Required.** Its id. One that is not there is no error. Up to 64 characters. |

### `arena.moveObject`

Moves something you made without making it anew. A carried item, a worn cloth and an attached model cannot be moved.

```luau
arena.moveObject({kind = "item", id = "core", at = {0, 5, 0}, velocity = {0, 3, 0}})
```

| Field | Type | |
|---|---|---|
| `kind` | `"zone"` `"item"` `"target"` `"rock"` `"cloth"` | **Required.** What it is. |
| `id` | `string` | **Required.** Its id. Up to 64 characters. |
| `at` | `Point` | **Required.** Where its middle goes. |
| `velocity` | `Point` | For a rock or an item: metres a second, 40 at most. Default: still. |

### `arena.setEnabled`

Switches something you made off and on again without losing it. Off, nobody sees it or touches it. With kind "pickup" it starts or stops the map's pickups that have this trigger id.

```luau
arena.setEnabled({kind = "item", id = "core", enabled = false})
```

| Field | Type | |
|---|---|---|
| `kind` | `"zone"` `"item"` `"target"` `"rock"` `"cloth"` `"attached"` `"pickup"` | **Required.** What it is. |
| `id` | `string` | **Required.** Its id. Up to 64 characters. |
| `enabled` | `boolean` | **Required.** On or off. Drop a carried item before switching it off. |

## Things the map places

Doors, lamps, sounds, effects, wind, lava, teleporters and triggers, by the name they have in the Arena Editor. Every one of that name answers. A name nothing has stops the script.

### `arena.mover`

Works a Mover. Doors and lifts take "open", "close", "lock" and "unlock"; a mover whose motion is "model" takes "place", "hide" and "reset".

```luau
arena.mover({name = "gate", action = "open"})
arena.mover({name = "panel", action = "place", at = {-8, 1, -4}, yaw = 30})
```

| Field | Type | |
|---|---|---|
| `name` | `string` | **Required.** Its name. |
| `action` | `"open"` `"close"` `"lock"` `"unlock"` `"place"` `"hide"` `"reset"` | **Required.** "open" works on a locked one too. "lock" stops people and triggers from opening it. "reset" also mends a broken model. |
| `at` | `Point` | For "place": where its pivot goes. |
| `yaw` | `number` | For "place": degrees from how it was made. Default: 0. |

### `arena.switch`

Turns lamps, sounds, effects, pushes, hazards, teleporters, ground and triggers on or off. Switched on again, a sound that does not loop is heard again. It arms a trigger that works once.

```luau
arena.switch({name = "alarm", on = true})
arena.switch({name = "fan", on = "toggle"})
```

| Field | Type | |
|---|---|---|
| `name` | `string` | **Required.** Their name. |
| `on` | `boolean` or `"toggle"` | **Required.** On, off, or the other way round. |

### `arena.lamp`

Changes how lamps look, whether they are on or not. What you leave out stays.

```luau
arena.lamp({name = "alarm", colour = {1, 0.1, 0}, intensity = 4, pattern = "pulse"})
```

| Field | Type | |
|---|---|---|
| `name` | `string` | **Required.** Their name. |
| `colour` | `Colour` | Each part 0 to 1. |
| `intensity` | `number` | How bright. 0 to 25. |
| `pattern` | `"steady"` `"flicker"` `"pulse"` `"strobe"` `"candle"` | How it burns. |

### `arena.trigger`

Sets the map's Triggers off. Does nothing while one is off or resting.

```luau
arena.trigger({name = "plate", player = 1})
```

| Field | Type | |
|---|---|---|
| `name` | `string` | **Required.** Their name. |
| `player` | `number` | As if this player had. |

### `arena.gate`

Opens or closes one way through a teleporter. To work teleporters by name, use `arena.switch`.

```luau
arena.gate({gate = 1, open = false})
```

| Field | Type | |
|---|---|---|
| `gate` | `number` | **Required.** Its number, from 1, in the order the map has them. A two-way teleporter counts as two. |
| `open` | `boolean` | **Required.** Open or shut. |

## Vehicles

The Kestrel is the only vehicle.

### `arena.spawnVehicle`

Puts a vehicle on the map. 255 at most.

```luau
arena.spawnVehicle({at = {3, 30, 4}, yaw = 90, kind = "buggy"})
```

| Field | Type | |
|---|---|---|
| `at` | `Point` | **Required.** Where. Nothing checks that there is room. |
| `yaw` | `number` | Which way it faces, in degrees. Default: 0. |
| `kind` | `"buggy"` | The Kestrel, which files call "buggy". Default: buggy. |

### `arena.board`

Puts a living player or bot in a vehicle. An error if the seat is taken or the other side has the vehicle.

```luau
arena.board({player = 1, seat = 0})
arena.board({player = 2, seat = 2, vehicle = 0})
```

| Field | Type | |
|---|---|---|
| `player` | `number` | **Required.** Who. |
| `seat` | `number` | 0 the driver, 1 and 4 the right and left steps, 2 and 3 the right and left of the rear. Default: 0. |
| `vehicle` | `number` | Which, from 0, in the order they joined the match. Default: the nearest with that seat free. |

### `arena.vehicles`

Rules for every vehicle this match.

```luau
arena.vehicles({driverShoots = true})
```

| Field | Type | |
|---|---|---|
| `driverShoots` | `boolean` | Whether drivers may fire from the wheel. They may not unless a script says so. |

## Bots

Bots play by themselves. Give one an order with `botGoal`, or take over parts of it with `botControl` and say what they do with `botDo`.

### `arena.addBot`

Adds a bot. An error when the match is full.

```luau
arena.addBot({name = "WARDEN", team = 1, level = "hard", personality = "guardian"})
```

| Field | Type | |
|---|---|---|
| `name` | `string` | What it is called. Up to 24 characters. Default: Bot and its number. |
| `team` | `number` | Its side, from 0. Default: the game chooses. |
| `level` | `"easy"` `"medium"` `"hard"` `"dynamic"` | How good it is, whatever the match is set to. Needs a game newer than build 156. Default: the match's. |
| `personality` | `string` | "steady", "marksman", "guardian", "hunter", "trickster" or "brawler", or one a mod adds. Needs a game newer than build 156. Default: the game chooses. |

### `arena.removeBot`

Takes a bot out of the match.

```luau
arena.removeBot({player = -1})
```

| Field | Type | |
|---|---|---|
| `player` | `number` | **Required.** The bot. A person is an error. |

### `arena.botGoal`

Tells bots where to go. They still fight and find their own way. Give one of `volumes`, `at`, `chase` and `item`. An order for one bot comes before one for its side, and that before one for all.

```luau
arena.botGoal({team = 1, at = {0, 1, 0}, priority = 0.6, deadline = 20})
arena.botGoal({player = -1, chase = 1})
arena.botGoal({item = "core"})
arena.botGoal({volumes = {"bunker1"}})
arena.botGoal({clear = true})
```

| Field | Type | |
|---|---|---|
| `player` | `number` | One bot. |
| `team` | `number` | The bots of one side. Default: every bot. |
| `volumes` | `{string}` | Zones of yours or shelters' rooms. Each bot goes to the nearest and stays in it. The first 8 count. |
| `at` | `Point` | A place. |
| `chase` | `number` | A player to go after. |
| `item` | `string` | An item of yours. |
| `priority` | `number` | From 0.5 it matters more than what they are about; from 0.9 they drop everything. 0 to 1. Default: 0. |
| `deadline` | `number` | Seconds until the order ends. They set off in time to make it. 0 to 600. Default: no end. |
| `clear` | `boolean` | Takes the order back. Default: false. |

### `arena.botControl`

Takes over parts of bots, or gives them back. Name a bot or a side; with neither, every bot. `botThink` then tells you ten times a second what each one sees, and `arena.botDo` moves it.

```luau
arena.botControl({player = -1, parts = {"goal", "aim"}})
arena.botControl({team = 1, parts = {"all"}, on = false})
```

| Field | Type | |
|---|---|---|
| `player` | `number` | One bot. |
| `team` | `number` | The bots of one side. |
| `parts` | a list of `"goal"` `"target"` `"aim"` `"fire"` `"move"` `"gun"` `"listen"` `"all"` | **Required.** "listen" takes nothing over and only calls `botThink`. |
| `on` | `boolean` | `false` gives them back. Default: true. |

### `arena.botDo`

Says what a bot does with the parts you control. It goes on doing it until you say otherwise; `jump` and `blast` are done once.

```luau
arena.botDo({player = -1, goal = {0, 1, 0}, look = {0, 2, 5}, target = 1, gun = "rocket", fire = true, blast = true, forward = 1, right = -0.5, crouch = false, jump = true})
```

| Field | Type | |
|---|---|---|
| `player` | `number` | **Required.** The bot. |
| `goal` | `Point` | Where to go. Needs "goal". |
| `look` | `Point` | What to look at. Needs "aim". |
| `target` | `number` | Who to fight, 0 for nobody. Needs "target". |
| `gun` | `string` | The gun to hold. Needs "gun". |
| `fire` | `boolean` | Needs "fire". |
| `blast` | `boolean` | One air blast. Needs "fire". |
| `forward` | `number` | Needs "move", as do the next three. -1 to 1. |
| `right` | `number` | Less than 0 is left. -1 to 1. |
| `crouch` | `boolean` | Stays down. |
| `jump` | `boolean` | One jump. |

### `arena.botHint`

Tells bots about a place. 64 at most; more are ignored.

```luau
arena.botHint({id = "nest", kind = "watch", at = {0, 8, 0}, radius = 10, team = 0})
```

| Field | Type | |
|---|---|---|
| `id` | `string` | **Required.** Your name for it. Up to 64 characters. |
| `kind` | `"spot"` `"watch"` `"avoid"` | **Required.** Somewhere good to be, to look at, or to stay away from. |
| `at` | `Point` | **Required.** Where. |
| `radius` | `number` | Metres. 0.5 to 100. Default: 5. |
| `team` | `number` | Only for one side's bots. Default: every bot. |

### `arena.removeBotHint`

Takes a hint back.

```luau
arena.removeBotHint({id = "nest"})
```

| Field | Type | |
|---|---|---|
| `id` | `string` | **Required.** Its id. Up to 64 characters. |

## Shelters and the button

For maps with Bunker and BombButton pieces, such as Midway.

### `arena.button`

Sets the lamp of the map's button. Standing on it calls `press` whatever the lamp shows.

```luau
arena.button({light = "flash"})
```

| Field | Type | |
|---|---|---|
| `light` | `"off"` `"on"` `"flash"` | **Required.** How it is lit. |

### `arena.bunkers`

Says which shelters take people in.

```luau
arena.bunkers({open = {1, 2}})
```

| Field | Type | |
|---|---|---|
| `open` | `{number}` | **Required.** Their numbers, from 1. Left out or empty, none. |

### `arena.doors`

Opens the shelters' doors, or closes them over a time. `sealed` is called when they are shut, unless `shut` is 0.

```luau
arena.doors({shut = 20, by = 1, motion = {{0, 20}, {5, 0.05}, {0.6, 0.05}, {0.6, 0.05}}})
arena.doors({open = true})
```

| Field | Type | |
|---|---|---|
| `open` | `boolean` | `true` opens them. Then leave the rest out. |
| `shut` | `number` | Seconds until they are sealed. 0 to 120. Default: 0. |
| `by` | `number` | Who has the credit for people caught outside. |
| `motion` | `{{number}}` | For each door of a shelter, in the order it has them: {how long before the end it is shut, how long it takes to close}, in seconds. |

## Callbacks

Write a function with one of these names in the table your script returns. It is given one table, `e`, with these fields. `arena.Tick`, `arena.Zone` and so on are their types.

### The match: callbacks

#### `start`

The match begins. Called once, before anything else: make your zones and items here.

| Field | Type | |
|---|---|---|
| `mode` | `string` | "deathmatch", "tdm", "ctf", "script" and so on. |
| `title` | `string` | "SCRIPTED" in a scripted match, otherwise empty. |
| `teams` | `number` | How many sides there are, or 0. |
| `scores` | `boolean` | Whether `arena.score` with a team and `arena.win` work. |
| `limit` | `number` | The score to reach in a scripted match, otherwise 0. |
| `seconds` | `number` | How long the match is. |
| `modifiers` | `{string}` | The ids of the mutators in play. |
| `settings` | `{[string]: string}` | Your mod's server settings, by id. |
| `volumes` | list of [`Volume`](#volume) | The boxes the map names. |
| `guns` | list of [`Gun`](#gun) | The guns of this match. |

#### `tick`

Ten times a second during play, with everything as it stands.

| Field | Type | |
|---|---|---|
| `time` | `number` | Seconds since the match began. |
| `remaining` | `number` | Seconds left. |
| `teams` | `number` | How many sides there are, or 0. |
| `scores` | `{number}` | Each side's score. In Luau side 0 is `scores[1]`. |
| `players` | list of [`Player`](#player) | Everyone, spectators included. |
| `items` | list of [`ItemState`](#itemstate) | Items that are on. |
| `rocks` | list of [`RockState`](#rockstate) | Boulders that are on. |

#### `timeUp`

Time ran out in a match your script scores (`arena.scoring`). Name a winner now with `arena.winner`, or the highest score wins.

No fields.

#### `flag`

Something happened to a flag in CAPTURE THE FLAG.

| Field | Type | |
|---|---|---|
| `action` | `"take"` `"return"` `"capture"` | What. |
| `player` | `number` | Who did it. |
| `team` | `number` | Their side. |
| `flagTeam` | `number` | Whose flag. |

### Players: callbacks

#### `playerJoined`

A person joined. Not called for bots.

| Field | Type | |
|---|---|---|
| `player` | `number` | Who. |
| `team` | `number` | Their side. |
| `spectator` | `boolean` | Whether they only watch for now. |

#### `playerLeft`

A person left. Forget what you kept under their id: the next person may be given it.

| Field | Type | |
|---|---|---|
| `player` | `number` | Who. |
| `team` | `number` | Their side. |
| `spectator` | `boolean` | Whether they only watched. |

#### `spawn`

Somebody came into play. A bot your script adds can be told of twice.

| Field | Type | |
|---|---|---|
| `player` | `number` | Who. |
| `team` | `number` | Their side. |
| `bot` | `boolean` | Whether they are a bot. |
| `at` | `Point` | Where, for a bot your script added. Not always there. |

#### `use`

A living player on foot pressed USE. Compare `at` with where your thing is to make a shop, a lever or a grab.

| Field | Type | |
|---|---|---|
| `player` | `number` | Who. |
| `team` | `number` | Their side. |
| `at` | `Point` | Their feet. |
| `aim` | `Point` | The way they look. |
| `taken` | `boolean` | A trigger of the map already answered it. |

### Fighting: callbacks

#### `damage`

Somebody is about to be hurt. Answer with `arena.damage` to change how much. Scripts are asked in turn, each after the one before.

| Field | Type | |
|---|---|---|
| `victim` | `number` | Who is hit. |
| `attacker` | `number` | Who did it, or 0. |
| `team` | `number` | The victim's side. |
| `attackerTeam` | `number` | The attacker's side, or -1. |
| `amount` | `number` | Points it will take. |
| `how` | `string` | The word for it in the feed. |
| `head` | `boolean` | Whether it hit the head. |

#### `death`

Somebody is dying. Answer with `arena.death` to change how it looks. Use `kill` to count deaths.

| Field | Type | |
|---|---|---|
| `victim` | `number` | Who. |
| `killer` | `number` | Who did it, or 0. |
| `instigator` | `number` | The same as `killer`. |
| `kind` | `"shot"` `"explosion"` `"behead"` `"void"` `"fire"` `"vehicle"` `"fall"` `"outofbounds"` `"burn"` `"crushed"` `"drowned"` `"impale"` | How it will look. |
| `burst` | `boolean` | Whether the body will burst. |
| `how` | `string` | The word for it in the feed. |
| `at` | `Point` | Where. |
| `velocity` | `Point` | How the body flies, metres a second. |
| `speed` | `number` | How fast that is. |
| `direction` | `Point` | Which way, one metre long. |

#### `kill`

Somebody died, however it happened.

| Field | Type | |
|---|---|---|
| `victim` | `number` | Who. |
| `killer` | `number` | Who did it, or 0 for nobody else. |
| `team` | `number` | The victim's side. |
| `killerTeam` | `number` | The killer's side, or -1. |
| `how` | `string` | The word for it in the feed. |
| `at` | `Point` | Where. |

#### `frag`

Somebody killed somebody else. `kill` is called as well.

| Field | Type | |
|---|---|---|
| `killer` | `number` | Who did it. |
| `victim` | `number` | Who died. |
| `how` | `string` | The word for it in the feed. |

#### `fired`

Somebody fired.

| Field | Type | |
|---|---|---|
| `player` | `number` | Who. |
| `gun` | `string` | With what. `rivet.null` when there is none. |
| `at` | `Point` | From where. |
| `direction` | `Point` | Which way, one metre long. |

#### `targetHit`

A target of yours was shot.

| Field | Type | |
|---|---|---|
| `target` | `string` | Its id. |
| `player` | `number` | Who. |
| `amount` | `number` | Points the shot is worth, at least 1. |
| `gun` | `string` | With what. `rivet.null` when there is none. |
| `at` | `Point` | Where it hit. |
| `distance` | `number` | Metres from the shooter's eye to where the target belongs. |

#### `targetBlast`

Somebody's air blast reached a target of yours. Nothing happens to it by itself.

| Field | Type | |
|---|---|---|
| `target` | `string` | Its id. |
| `player` | `number` | Who. |

### Things and places: callbacks

#### `zone`

A living player came into a zone.

| Field | Type | |
|---|---|---|
| `zone` | `string` | Its id. |
| `player` | `number` | Who. |
| `team` | `number` | Their side. |
| `name` | `string` | Their name. |

#### `zoneExit`

A player left a zone, died in it, or left the match from it.

| Field | Type | |
|---|---|---|
| `zone` | `string` | Its id. |
| `player` | `number` | Who. |
| `team` | `number` | Their side. |
| `name` | `string` | Their name. |

#### `pickup`

Somebody picked up an item of a script's.

| Field | Type | |
|---|---|---|
| `item` | `string` | Its id. |
| `player` | `number` | Who. |
| `team` | `number` | Their side. |

#### `drop`

An item was dropped.

| Field | Type | |
|---|---|---|
| `item` | `string` | Its id. |
| `player` | `number` | Who had it. |
| `how` | `"died"` `"left"` `"script"` | They died, left the match, or `arena.drop` did it. |
| `at` | `Point` | Where. |

#### `itemLost`

An item fell out of the map. It still exists: put it back with `arena.moveObject`.

| Field | Type | |
|---|---|---|
| `item` | `string` | Its id. |

#### `powerup`

Somebody took one of the map's power-ups.

| Field | Type | |
|---|---|---|
| `player` | `number` | Who. |
| `team` | `number` | Their side. |
| `kind` | `string` | Which, as `arena.powerup` calls it. |
| `tag` | `string` | The map's own name for that pickup, or empty. |
| `seconds` | `number` | How long it lasts. |
| `strength` | `number` | How strong it is. |
| `scripted` | `boolean` | The map left it to you: the game gave nothing. |
| `at` | `Point` | Where. |

#### `trigger`

A Trigger with a name was set off.

| Field | Type | |
|---|---|---|
| `trigger` | `string` | Its name. |
| `player` | `number` | Who, or 0 for a clock, a script or another trigger. |
| `team` | `number` | Their side, or -1. |
| `at` | `Point` | Its middle. |

#### `mover`

A Mover with a name began to open, came to rest, was hit or broke.

| Field | Type | |
|---|---|---|
| `mover` | `string` | Its name. |
| `state` | `"opening"` `"closed"` `"hit"` `"broken"` | What happened. |
| `at` | `Point` | Where. Not for "closed". Not always there. |
| `player` | `number` | Who, for "hit" and "broken". Not always there. |
| `health` | `number` | What it has left, for "hit" and "broken". Not always there. |

#### `rockGone`

A boulder fell out of the map or was two minutes old.

| Field | Type | |
|---|---|---|
| `rock` | `string` | Its id. |

#### `crushed`

A boulder ran somebody over. `kill` is called as well.

| Field | Type | |
|---|---|---|
| `rock` | `string` | Its id. |
| `player` | `number` | Who. |
| `team` | `number` | Their side. |

### Bots: callbacks

#### `botThink`

Ten times a second, just before `tick`, while you control part of a bot (`arena.botControl`).

| Field | Type | |
|---|---|---|
| `time` | `number` | Seconds since the match began. |
| `bots` | list of [`Bot`](#bot) | Each bot you control part of. |

### Shelters and the button: callbacks

#### `press`

Somebody stepped on the map's button.

| Field | Type | |
|---|---|---|
| `player` | `number` | Who. |
| `time` | `number` | Seconds since the match began. |
| `at` | `Point` | Where the button is. |

#### `sealed`

The shelters' doors have shut.

| Field | Type | |
|---|---|---|
| `sheltered` | `{number}` | The living players inside. |

## Shapes

What the callbacks' lists are made of.

### `Point`

A place or a direction: {x, y, z} in metres, y up, less than 2 km from the middle of the map.

### `Colour`

{red, green, blue}, each 0 to 1. Above 1 glows where a command allows it.

### `Volume`

A named box of the map.

| Field | Type | |
|---|---|---|
| `name` | `string` | What `arena.zone` and `arena.botGoal` call it. |
| `min` | `Point` | Its smallest corner. |
| `max` | `Point` | Its largest. |

### `Gun`

A gun of this match.

| Field | Type | |
|---|---|---|
| `id` | `string` | What commands call it. |
| `title` | `string` | What players call it. |
| `role` | `string` | "rocket", "rail", "guided" or "melee", for a gun that is one of those. `rivet.null` when there is none. |
| `power` | `number` | Its place from weakest to strongest. |

### `Player`

Somebody in the match.

| Field | Type | |
|---|---|---|
| `id` | `number` | Their id: less than 0 for a bot. |
| `name` | `string` | Their name. |
| `team` | `number` | Their side from 0, or -1 for none. |
| `bot` | `boolean` | Whether they are a bot. |
| `spectator` | `boolean` | Whether they only watch. |
| `alive` | `boolean` | In play and not dead. |
| `at` | `Point` | Their feet. |
| `aim` | `Point` | The way they look, one metre long. |
| `health` | `number` | Points of health. |
| `armour` | `number` | Points of armour. |
| `gun` | `string` | The gun in hand. `rivet.null` when there is none. |
| `ammo` | `number` | Rounds left in it. |
| `kills` | `number` | This match. |
| `deaths` | `number` | This match. |
| `score` | `number` | Their own score: flags, or what `arena.score` gave them. |
| `frozen` | `boolean` | By `arena.freeze`. |
| `sheltered` | `boolean` | In a shelter that takes people in. |

### `ItemState`

One of the scripts' items.

| Field | Type | |
|---|---|---|
| `id` | `string` | Its id. |
| `at` | `Point` | Where it is. |
| `carrier` | `number` | Who carries it, or 0. |

### `RockState`

One of the scripts' boulders.

| Field | Type | |
|---|---|---|
| `id` | `string` | Its id. |
| `at` | `Point` | Where it is. |
| `velocity` | `Point` | Metres a second. |
| `radius` | `number` | Metres. |

### `Seen`

Somebody a bot can see now.

| Field | Type | |
|---|---|---|
| `id` | `number` | Who. |
| `team` | `number` | Their side. |
| `enemy` | `boolean` | Whether the bot fights them. |
| `at` | `Point` | Their feet. |
| `health` | `number` | Points of health. |

### `Known`

Somebody a bot remembers seeing or hearing.

| Field | Type | |
|---|---|---|
| `id` | `number` | Who. |
| `enemy` | `boolean` | Whether the bot fights them. |
| `at` | `Point` | Where they were. |
| `age` | `number` | How long ago: smaller is fresher. |

### `Ping`

A mark one of the bot's side has made.

| Field | Type | |
|---|---|---|
| `from` | `number` | Whose it is. |
| `kind` | `"place"` `"enemy"` `"ownflag"` `"enemyflag"` `"vehicle"` `"ride"` `"point"` | What it marks. |
| `at` | `Point` | Where. |
| `target` | `number` | The player it is on, or 0. |
| `age` | `number` | How long ago: smaller is fresher. |

### `Bot`

A bot you control part of.

| Field | Type | |
|---|---|---|
| `id` | `number` | Its id, less than 0. |
| `name` | `string` | Its name. |
| `team` | `number` | Its side from 0, or -1 for none. |
| `at` | `Point` | Its feet. |
| `alive` | `boolean` | Whether it is alive. |
| `health` | `number` | Points of health. |
| `yaw` | `number` | Which way it faces, in degrees. |
| `pitch` | `number` | How far up it looks, in degrees. |
| `grounded` | `boolean` | Whether it stands on something. |
| `gun` | `string` | The gun in hand. `rivet.null` when there is none. |
| `ammo` | `number` | Rounds left in it. |
| `goal` | `Point` | Where it is going. `rivet.null` when there is none. |
| `arrived` | `boolean` | Within a metre and a half of it. |
| `controls` | `{string}` | The parts you control. |
| `personality` | `string` | Its personality's id. Needs a game newer than build 156. Not always there. |
| `level` | `string` | "easy", "medium", "hard" or "dynamic". Needs a game newer than build 156. Not always there. |
| `target` | `number` | Who it is fighting, or 0. Not always there. |
| `sees` | list of [`Seen`](#seen) | Who it can see now. Not always there. |
| `knows` | list of [`Known`](#known) | Who it remembers. Not always there. |
| `pings` | list of [`Ping`](#ping) | What its side has marked. Not always there. |
