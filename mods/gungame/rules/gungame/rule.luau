--!strict
-- GUN GAME: everyone starts with the weakest gun. A frag moves you up one, dying by your own hand or a fall moves you
-- down one, and a frag with the last gun wins. If time runs out, whoever is furthest up wins.
--
-- It is written as any mod's rule is: the game's events and commands, nothing else (the game's docs/MODS.md).
-- The mutator itself (modifiers.json) takes the pickups off the map and the limit off the ammunition.

type Gun = { id: string, title: string, power: number }

-- The guns in the order they are climbed, how far up each player is (1 is the first gun), and their frags with it.
local ladder: { Gun } = {}
local rung: { [number]: number } = {}
local frags: { [number]: number } = {}
-- The host's choices (mod.json's settings, set in MODS): frags to move up, and whether a fall moves you down.
local kills, falls = 1, true

local rules = {}

-- Puts a player on a rung: their score, the one gun they hold, and the line at the foot of their screen.
local function place(id: number, at: number)
	rung[id] = at
	frags[id] = frags[id] or 0
	local gun = ladder[at]
	rivet.emit("arena.score", { player = id, total = at })
	rivet.emit("arena.loadout", { player = id, guns = { gun.id } })
	if id > 0 then
		local after, left = ladder[at + 1], kills - frags[id]
		local more = if left == 1 then "ONE MORE FRAG" else left .. " MORE FRAGS"
		rivet.emit("arena.readout", {
			player = id,
			text = "GUN " .. at .. " OF " .. #ladder .. "\n" .. (if not after then more .. (if left == 1 then " WINS" else " TO WIN")
				elseif kills > 1 then more .. ": " .. after.title else "NEXT: " .. after.title),
		})
	end
end

function rules.start(e)
	ladder, rung, frags = {}, {}, {}
	kills, falls = tonumber(e.settings.kills) or 1, e.settings.falls ~= "off"
	-- Every gun in the match, the game's own and other mods' too, weakest first. The nuke is flown, not held.
	local all = {}
	for _, gun in ipairs(e.guns) do
		if gun.role ~= "guided" then
			table.insert(all, gun)
			if e.settings["gun_" .. gun.id] ~= "off" then table.insert(ladder, gun) end
		end
	end
	-- One gun is nothing to climb.
	if #ladder < 2 then ladder = all end
	table.sort(ladder, function(a, b) return a.power < b.power end)
	-- The match no longer ends at a frag limit, and the standings go by the gun each player is on.
	rivet.emit("arena.scoring", { title = "GUN" })
end

function rules.playerJoined(e)
	if not e.spectator then place(e.player, 1) end
end

function rules.playerLeft(e)
	rung[e.player], frags[e.player] = nil, nil
end

-- Whoever is playing and has no rung yet: those here at the start, bots, and spectators who joined in.
function rules.tick(e)
	for _, p in ipairs(e.players) do
		if not rung[p.id] and not p.spectator then place(p.id, 1) end
	end
end

function rules.kill(e)
	if e.killer == 0 then
		-- Nobody's frag: their own rocket, or the void.
		local at = rung[e.victim]
		if at and at > 1 and falls then
			frags[e.victim] = 0
			place(e.victim, at - 1)
		end
		return
	end
	-- In team deathmatch a frag on your own side earns nothing.
	if e.team >= 0 and e.team == e.killerTeam then return end
	local at = rung[e.killer] or 1
	frags[e.killer] = (frags[e.killer] or 0) + 1
	if frags[e.killer] < kills then return place(e.killer, at) end
	frags[e.killer] = 0
	if at >= #ladder then
		rivet.emit("arena.winner", { player = e.killer })
		return
	end
	place(e.killer, at + 1)
	if at + 1 == #ladder and e.killer > 0 then
		rivet.emit("arena.message", { player = e.killer, text = "LAST GUN", seconds = 2 })
	end
end

-- Those a gun kills burn.
function rules.death(e)
	if e.kind == "shot" or e.kind == "explosion" or e.kind == "behead" then
		rivet.emit("arena.death", { kind = "fire" })
	end
end

return rules
