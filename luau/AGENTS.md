# Writing a script for this Impulse Arena map

Instructions for an AI assistant, and for anyone else. Impulse Arena is a fast first-person arena shooter. This folder is one map, and `main.luau` is its script, written in Luau. The script runs on the match's server and decides rules: zones, scores, things to carry, doors, bots, messages.

## The files

| File | What it is |
|---|---|
| `main.luau` | The script. This is the file to write |
| `.api/API.md` | Every command, callback, field, limit and default. **Look here before you use one. Nothing else exists** |
| `arena.luau` | The commands as functions, with types. Do not change it |
| `map.rivetscene` | The map, as JSON. Read it to find places and names. Do not write to it: the Arena Editor may have it open |
| `.api/test.cmd` | Plays the map for a few seconds with bots and prints what the script did wrong. Not there in a folder set up by hand |

## How to work

1. Read `main.luau`, then the parts of `.api/API.md` you need. Search it for `### ` and a command's name, such as ``### `arena.zone` ``, or for `#### ` and a callback's name.
2. Get real positions and names from `map.rivetscene` (below). Do not guess them.
3. Write the script.
4. Run `.api\test.cmd`. Mend what it says and run it again until it prints `OK`. Bots play the test, so a script that waits for a person to press USE is not shown to work by it. Say so.
5. Tell the person what to look for when they press F5 in the Arena Editor, or PLAY in its first window.

## Rules that are easy to get wrong

- Start with `--!strict` and `local arena = require("arena")`. Return one table of callbacks at the end.
- Call commands as `arena.name({field = value})`. **Do not invent commands, fields or callbacks**, and do not use Roblox's: there is no `game`, `workspace`, `script`, `Instance`, `Vector3`, `wait()` or `print`.
- **Commands return nothing and happen after the callback ends.** To learn what became of one, look at `e.players`, `e.items` and the rest in the next `tick`.
- **One mistake stops the whole script for that match.** A player id that has left, a name the map does not have and a missing required field are all mistakes. Check before you ask: `if p.alive then`.
- A position is `{x, y, z}` in metres with **y up**. `{x = 1}` is wrong. Luau lists start at 1, so x is `at[1]`, y is `at[2]` and z is `at[3]`.
- **Sides count from 0**: 0 is BLUE, 1 is RED. In `tick`, side 0's score is `e.scores[1]`.
- Players are numbers. Bots are less than 0. Nobody is 0.
- A field the reference marks that way holds `rivet.null` and not `nil` when there is nothing: `if p.gun ~= rivet.null then`.
- `tick` comes ten times a second. Change a readout only when its words change, and do not send banners from every tick.
- `arena.score` needs `arena.scoring` first, in `start`.
- Time things with `task.delay(seconds, callback)` or `task.wait(seconds)`, or compare `e.time`. Never loop until something happens: a slow script is stopped.
- Forget what you kept about a player in `playerLeft`. The next person can be given the same number.
- Keep words for players short. The banner holds 120 characters.
- Nothing is kept from one match to the next, and there are no files or network.

If what the person wants needs something the reference does not have, such as a menu, a new projectile, a cut scene or saved progress, say that it cannot be done yet and offer the nearest thing that can.

## Finding places and names in the map

`map.rivetscene` holds `entities`. Each has a `name`, a `localTransform.position` with `x`, `y` and `z` in metres, and `components` with a `type` and `properties`.

| To find | Look for |
|---|---|
| Where people start | `ImpulseArena.Spawn` |
| A named box to use in `arena.zone({id = ..., volume = ...})` | `ImpulseArena.Volume`, its `name` property |
| Doors, lifts and moving models for `arena.mover` | `ImpulseArena.Mover`, its `name` property |
| What `arena.switch`, `arena.lamp` and `arena.trigger` work | `ImpulseArena.Lamp`, `Sound`, `Effect`, `Push`, `Hurt` and `Trigger`, their `name` property |
| Floors and walls | Entities with a `brush`: `size` is the whole box, and the position is its middle |

A thing with an empty `name` property cannot be worked by a script. Ask the person to name it in the Arena Editor.

## The `uses` list

The map lists the commands its script may give, in the `script` setting of its `ImpulseArena.Map` component. The Arena Editor adds the ones `main.luau` calls when it packs the map. Build 156 and older do not: there, every command has to be in `uses` by hand, such as `"arena.zone"`, or the script stops with `capability denied`.

## Which mode it plays in

With `"mode": false` in that same `script` setting, the script adds to the map's own modes, such as DEATHMATCH. Without it or with `true`, the map can be played as SCRIPTED, where the script is the whole game. `arena.timer`, `arena.win` and a side's score with `arena.score({team = ...})` only work there. Ask the person to change the setting with the map closed in the Arena Editor.

## Worked examples

### Hold the middle

```luau
--!strict
local arena = require("arena")
local rules = {}
local inside: {[number]: boolean} = {}

function rules.start(e: arena.Start)
	arena.scoring({title = "HOLD"})
	arena.zone({id = "hill", min = {-4, -1, -4}, max = {4, 5, 4}})
	arena.label({id = "hill", at = {0, 4, 0}, text = "HOLD THIS"})
	-- Bots come too, or the hill is empty when one person plays.
	arena.botGoal({volumes = {"hill"}, priority = 0.6})
end

function rules.zone(e: arena.Zone) inside[e.player] = true end
function rules.zoneExit(e: arena.ZoneExit) inside[e.player] = nil end

-- A point a second to whoever holds it alone.
local nextPoint = 0
function rules.tick(e: arena.Tick)
	if e.time < nextPoint then return end
	nextPoint = e.time + 1
	local holder, count = 0, 0
	for _, p in e.players do
		if p.alive and inside[p.id] then
			holder = p.id
			count += 1
		end
	end
	if count == 1 then arena.score({player = holder, points = 1}) end
end

return rules
```

### Carry something home

```luau
--!strict
local arena = require("arena")
local rules = {}
local HOME = {10, 1, 0}

local function putBack()
	arena.item({id = "core", at = HOME, appearance = "mega", size = 0.8})
end

function rules.start(e: arena.Start)
	arena.scoring({title = "CORES"})
	arena.zone({id = "goal", min = {-13, -1, -3}, max = {-7, 4, 3}})
	arena.label({id = "goal", at = {-10, 3, 0}, text = "BRING IT HERE"})
	putBack()
	arena.botGoal({item = "core", priority = 0.5})
end

local carrier = 0
function rules.pickup(e: arena.Pickup)
	carrier = e.player
	arena.mark({player = e.player, on = true})
	arena.say({text = "The core is on the move"})
	-- A bot that has it takes it home.
	if e.player < 0 then arena.botGoal({player = e.player, volumes = {"goal"}, priority = 1}) end
end

-- However they lose it: killed, gone, or taken by this script.
function rules.drop(e: arena.Drop)
	carrier = 0
	if e.how ~= "left" then arena.mark({player = e.player, on = false}) end
	if e.player < 0 and e.how ~= "left" then arena.botGoal({player = e.player, clear = true}) end
end

function rules.zone(e: arena.Zone)
	if e.zone ~= "goal" or e.player ~= carrier then return end
	arena.score({player = e.player, points = 1})
	arena.message({text = e.name .. " BROUGHT IT HOME", seconds = 3})
	arena.drop({id = "core"})
	arena.moveObject({kind = "item", id = "core", at = HOME})
end

-- It fell out of the map.
function rules.itemLost(e: arena.ItemLost) putBack() end

return rules
```

### Something that happens every so often

```luau
--!strict
local arena = require("arena")
local rules = {}

local function storm()
	arena.alert({title = "STORM IN {n}", seconds = 5, advice = "KEEP AWAY FROM THE MIDDLE"})
	task.wait(5)
	arena.alert({})
	arena.blast({at = {0, 1, 0}, radius = 8, damage = 60, how = "struck"})
	-- The clock stands still when the match ends, and a new match cancels what waits.
	task.delay(20, storm)
end

function rules.start(e: arena.Start)
	task.delay(10, storm)
end

return rules
```
