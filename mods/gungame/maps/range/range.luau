--!strict
-- The Shooting Range's rules (the Gun Game mod's practice mode, docs/MODS.md). The map is the deck, the stands and
-- the guns on them; this script stands the targets down the lanes, names the lanes and the guns, and keeps the score
-- of the shooting: hits, damage, damage a second, accuracy and streaks. It is written as any map's script is: the
-- game's events and commands, nothing else. Where the targets and words go is layout.luau
-- (tools/build-range-map.py writes it).

local layout = require("layout")

local range = {}

local hits, damage, shots, streak, best = 0, 0, 0, 0, 0
local lastAt, now = -10, 0
local last = ""
local recent: { { at: number, amount: number } } = {}

local function readout()
	local dealt = 0
	for _, h in ipairs(recent) do dealt += h.amount end
	local accuracy = if shots > 0 then math.min(100, math.floor(hits * 100 / shots)) else 0
	local line = string.format("HITS %d    DAMAGE %d    DPS %d    ACCURACY %d%%    BEST STREAK %d", hits, damage, math.floor(dealt / 3), accuracy, best)
	if last ~= "" then line ..= "    LAST HIT " .. last end
	rivet.emit("arena.readout", { text = string.format("WALK OVER A GUN TO TAKE IT    1-%d / WHEEL  SWITCH    ESCAPE  MENU\n", layout.guns) .. line })
end

function range.start(_e)
	hits, damage, shots, streak, best, lastAt, last = 0, 0, 0, 0, 0, -10, ""
	recent = {}
	for _, t in ipairs(layout.targets) do
		rivet.emit("arena.target", { id = t.id, model = t.model, at = t.at, size = t.size, sway = t.sway, yaw = 90, rest = 1.6 })
	end
	for _, l in ipairs(layout.labels) do rivet.emit("arena.label", { id = l.id, at = l.at, text = l.text }) end
	rivet.emit("arena.message", { text = "SHOOTING RANGE", seconds = 2 })
	readout()
end

function range.fired(_e)
	shots += 1
end

function range.targetHit(e)
	hits += 1
	damage += e.amount
	table.insert(recent, { at = now, amount = e.amount })
	-- How far down the lane the target stands, from the firing line.
	last = string.format("%d m", math.floor(e.distance + 0.5))
	-- A streak: hits each within a second and a half of the last. Its call goes up at three and every five after.
	streak = if now - lastAt < 1.5 then streak + 1 else 1
	lastAt = now
	best = math.max(best, streak)
	if e.distance >= 50 and e.amount >= 40 then
		rivet.emit("arena.message", { text = "LONG SHOT", seconds = 1.4 })
	elseif streak == 3 or streak % 5 == 0 then
		local call = if streak >= 15 then "UNSTOPPABLE" elseif streak >= 10 then "RAMPAGE" else "STREAK"
		rivet.emit("arena.message", { text = string.format("%s  x%d", call, streak), seconds = 1.4 })
	end
	readout()
end

-- Ten times a second: the damage a second counts only the last three seconds.
function range.tick(e)
	now = e.time
	local kept = {}
	for _, h in ipairs(recent) do if now - h.at <= 3 then table.insert(kept, h) end end
	if #kept ~= #recent then recent = kept; readout() end
end

return range
