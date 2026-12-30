--!strict
-- HUNTING PACKS, the Packs mod's rule script (docs/MODS.md, "Bots"): a worked example of a mod rewriting what bots do.
-- The game still moves them, aims for them and decides when they shoot; this script only takes where they go.
--
-- Each side's bots share what they know. While any of them has seen, heard or been told of an enemy in the last few
-- seconds (botThink's sees and knows: only what the bots themselves perceive, never where everyone really is), the
-- side's bots take the freshest and close on it together, spread round it so they come at it from more than one side.
-- With nobody to hunt, the script hands the goal back and the bots play as the game would have them.

local FRESH = 6        -- seconds a sighting is worth hunting
local RING = 5         -- metres round the quarry the pack spreads to

local rules = {}
local hunting: { [number]: boolean } = {}

function rules.start(_e)
	hunting = {}
	-- Hear about every bot without taking anything yet.
	rivet.emit("arena.botControl", { parts = { "listen" }, on = true })
end

function rules.botThink(e)
	local quarry: { [number]: { at: { number }, age: number } } = {}
	local packs: { [number]: { any } } = {}
	for _, b in ipairs(e.bots) do
		if b.alive and (b.team == 0 or b.team == 1) then
			packs[b.team] = packs[b.team] or {}
			table.insert(packs[b.team], b)
			local best = quarry[b.team]
			for _, s in ipairs(b.sees) do
				if s.enemy and (best == nil or best.age > 0) then best = { at = s.at, age = 0 } end
			end
			for _, k in ipairs(b.knows) do
				if k.enemy and k.age < FRESH and (best == nil or k.age < best.age) then best = { at = k.at, age = k.age } end
			end
			quarry[b.team] = best
		end
	end
	for team = 0, 1 do
		local q, pack = quarry[team], packs[team]
		if q ~= nil and pack ~= nil then
			if not hunting[team] then
				hunting[team] = true
				rivet.emit("arena.botControl", { team = team, parts = { "goal" }, on = true })
			end
			for i, b in ipairs(pack) do
				local a = (i / #pack) * math.pi * 2
				rivet.emit("arena.botDo", { player = b.id, goal = { q.at[1] + math.cos(a) * RING, q.at[2], q.at[3] + math.sin(a) * RING } })
			end
		elseif hunting[team] then
			hunting[team] = false
			rivet.emit("arena.botControl", { team = team, parts = { "goal" }, on = false })
		end
	end
end

return rules
