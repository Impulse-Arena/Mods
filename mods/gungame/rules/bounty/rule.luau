--!strict
-- BOUNTY, the Gun Game mod's rule script (docs/MODS.md): whoever leads on frags wears a red shell everyone can
-- see. It is written as any mod's rule is: the game's events and commands, nothing else.

local frags: { [number]: number } = {}
local marked = 0

local rules = {}

local function lead(): number
	local best, who = 0, 0
	for id, n in pairs(frags) do
		if n > best or (n == best and id < who) then best, who = n, id end
	end
	return who
end

local function crown()
	local who = lead()
	if who == marked then return end
	if marked ~= 0 then rivet.emit("arena.mark", { player = marked, on = false }) end
	marked = who
	if who ~= 0 then
		rivet.emit("arena.mark", { player = who, on = true })
		rivet.emit("arena.say", { text = "A bounty is on the leader" })
	end
end

function rules.start(_e)
	frags = {}
	marked = 0
end

function rules.frag(e)
	if e.killer ~= 0 and e.killer ~= e.victim then frags[e.killer] = (frags[e.killer] or 0) + 1 end
	crown()
end

-- A player who left takes their count with them.
function rules.tick(e)
	local here: { [number]: boolean } = {}
	for _, p in ipairs(e.players) do here[p.id] = true end
	for id in pairs(frags) do if not here[id] then frags[id] = nil end end
	if marked ~= 0 and not here[marked] then marked = 0; crown() end
end

return rules
