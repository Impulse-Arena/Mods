--!strict
-- A small script to start from: a zone in the middle of the map gives whoever reaches it a point.
local arena = require("arena")
local rules = {}

-- The match begins: make what the map does not have.
function rules.start(e: arena.Start)
	arena.scoring({title = "VISITS"})
	arena.zone({id = "middle", min = {-3, -2, -3}, max = {3, 6, 3}})
	arena.label({id = "middle", at = {0, 4, 0}, text = "GET HERE"})
end

-- Somebody came into a zone.
function rules.zone(e: arena.Zone)
	if e.zone ~= "middle" then return end
	arena.score({player = e.player, points = 1})
	arena.message({text = e.name .. " GOT THERE", seconds = 2})
end

-- Ten times a second, with everything as it stands.
local shown = ""
function rules.tick(e: arena.Tick)
	local text = "TIME LEFT " .. math.ceil(e.remaining)
	if text == shown then return end
	shown = text
	arena.readout({text = text})
end

return rules
