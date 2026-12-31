--!strict
-- HUNTING PACKS: bots of a side talk to each other. radio.luau has what they say and do about it; this carries it to and
-- from the game. The game still moves, aims and fires them, and keeps every flag job. A bot with no order plays exactly
-- as it does without this mod.
local radio = require("radio")

local HOLD = 1.5     -- seconds an order stands unless it is given again: a script that stopped leaves nobody led about
local BOMB = 24      -- seconds from a bomb button to the all clear, when bots have a bunker to get to
local WORDS = { contact = "%s: ENEMY SEEN", help = "%s: NEED HELP" }

local rules = {}
local state = radio.new(nil)
local teams = 0
local text = false
local names: { [number]: string } = {}
local shown: { [number]: number } = {}

local function clear(team: number)
	if shown[team] then
		shown[team] = nil
		rivet.emit("arena.readout", { team = team, text = "" })
	end
end

function rules.start(e)
	state = radio.new(e.mode)
	teams = e.teams or 0
	text = e.settings ~= nil and e.settings.radio == "on"
	names, shown = {}, {}
	-- To hear what each bot perceives, side by side, so that one who joins later is heard too. Nothing is taken over.
	for team = 0, teams - 1 do rivet.emit("arena.botControl", { team = team, parts = { "listen" }, on = true }) end
end

function rules.flag(e) radio.flag(state, e.action, e.player, e.flagTeam) end
function rules.kill(e) radio.fell(state, e.victim) end
function rules.playerLeft(e) radio.left(state, e.player) end
function rules.press(e) radio.hush(state, e.time + BOMB) end

function rules.botThink(e)
	for _, b in ipairs(e.bots) do names[b.id] = b.name end
	local orders, calls = radio.think(state, e.time, e.bots)
	for _, o in ipairs(orders) do
		if o.at then
			rivet.emit("arena.botGoal", { player = o.player, at = o.at, deadline = HOLD })
		else
			rivet.emit("arena.botGoal", { player = o.player, clear = true })
		end
	end
	if not text then return end
	for _, c in ipairs(calls) do
		shown[c.team] = e.time + 3
		rivet.emit("arena.readout", { team = c.team, text = string.format((WORDS :: any)[c.kind], names[c.from] or "BOT") })
	end
	for team, till in pairs(shown) do if e.time >= till then clear(team) end end
end

return rules
