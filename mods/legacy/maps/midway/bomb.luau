--!strict
-- Midway's bomb: all of it is this script. The game gives the map a button (ImpulseArena.BombButton: the script hears
-- "press" when someone steps on it) and two bunkers with doors (ImpulseArena.Bunker: arena.doors closes and opens them,
-- arena.bunkers says which take people in, and every player in the tick says whether they are sheltered). Everything
-- the bomb means is here: when the button is live, the alarm, the count and the klaxon, the words on everyone's screen,
-- the blast, who dies, and the all clear. Change a number below and the bomb changes with it, no game code involved.

local ARM = 20           -- seconds before the button first comes live
local COUNTDOWN = 15     -- seconds from the press to the blast; the doors are sealed as it ends
local LETHAL = 5         -- seconds the doors stay sealed after the blast
local RECHARGE = 75      -- seconds after the all clear before the button is live again
local RADIUS = 80        -- metres: the whole station
local POWER = 30         -- m/s, at the blast
local RESPAWN = 10       -- seconds the bomb's dead wait
local SINGLE_BUNKER = 0  -- at this many people or fewer only one bunker, chosen at random, is open (0: never)
local NAMES = { "WEST (BLUE)", "EAST (ORANGE)" }


local rules = {}
local players: { { id: number, at: { number }, alive: boolean, sheltered: boolean, bot: boolean } } = {}
-- phase: "arming" (button dark), "ready" (live), "countdown", "lethal"
-- Everything timed runs on the engine's task clock (task.delay, task.wait), which a new match clears before `start`.
local state = { phase = "arming", by = 0, open = 0,
	at = { 0, 0, 0 }, spared = {} :: { [number]: boolean } }

local function hold(on: boolean)
	for _, p in ipairs(players) do rivet.emit("arena.respawn", { player = p.id, allowed = not on }) end
end

local function arming(seconds: number)
	state.phase = "arming"
	rivet.emit("arena.button", { light = "off" })
	rivet.emit("arena.status", { text = "BOMB BUTTON {n}s", seconds = seconds })
	task.delay(seconds, function()
		state.phase = "ready"
		rivet.emit("arena.button", { light = "on" })
		rivet.emit("arena.status", { text = "BOMB BUTTON LIVE" })
	end)
end

-- Everyone alive within reach and not spared dies, thrown outward and up, harder the nearer they stood.
local function wave(power: number)
	for _, p in ipairs(players) do
		if p.alive and not state.spared[p.id] then
			local dx, dy, dz = p.at[1] - state.at[1], p.at[2] - state.at[2], p.at[3] - state.at[3]
			local distance = math.sqrt(dx * dx + dy * dy + dz * dz)
			if distance <= RADIUS then
				local flat = math.max(math.sqrt(dx * dx + dz * dz), 0.1)
				local near = 1 - 0.6 * distance / RADIUS
				rivet.emit("arena.kill", { player = p.id, by = state.by, how = "vaporised", respawn = RESPAWN,
					velocity = { dx / flat * power * near, power * 0.55 * near + 4, dz / flat * power * near } })
			end
		end
	end
end

function rules.start(_e)
	rivet.emit("arena.doors", { open = true })
	rivet.emit("arena.bunkers", { open = { 1, 2 } })
	rivet.emit("arena.alert", {})
	rivet.emit("arena.botGoal", { clear = true })
	arming(ARM)
end

function rules.press(e)
	if state.phase ~= "ready" then return end
	local people = 0
	for _, p in ipairs(players) do if not p.bot then people += 1 end end
	local seconds = COUNTDOWN
	state.open = 0
	if people <= SINGLE_BUNKER then
		state.open = math.random(1, 2)
		seconds += 4
		rivet.emit("arena.bunkers", { open = { state.open } })
	end
	state.phase, state.by, state.at = "countdown", e.player, e.at
	-- The announcer calls 3, 2, 1 a second apart and the blast (the doors sealing) is "0". They run on
	-- the host's step, so they land on the second with the doors.
	task.delay(seconds - 3, function()
		for n = 3, 1, -1 do
			if state.phase ~= "countdown" then return end
			rivet.emit("arena.sound", { name = "count" .. n })
			if n > 1 then task.wait(1) end
		end
	end)
	-- The klaxon whoops under the count.
	task.delay(0, function()
		while state.phase == "countdown" do
			rivet.emit("arena.sound", { name = "siren" })
			task.wait(1.1)
		end
	end)
	-- Each pair is seconds before the blast to seal and travel time, in prefab order.
	-- The main shutter descends over the full warning, even when the warning is extended.
	rivet.emit("arena.doors", { shut = seconds, by = e.player, motion = {
		{ 0, seconds }, { 5, 0.3 }, { 0.6, 0.3 }, { 0.6, 0.3 },
	} })
	rivet.emit("arena.button", { light = "flash" })
	rivet.emit("arena.status", {})
	rivet.emit("arena.sound", { name = "alarm" })
	-- The bots are told where safety is and by when; each weighs it against the fight it is in (CONTENT.md, bots).
	rivet.emit("arena.botGoal", { volumes = state.open == 0 and { "bunker1", "bunker2", "bunker1-lower", "bunker2-lower" }
		or { "bunker" .. state.open, "bunker" .. state.open .. "-lower" },
		priority = 0.8, deadline = seconds })
	local where = state.open == 0 and "GET INSIDE A BUNKER" or "ONLY THE " .. NAMES[state.open] .. " BUNKER IS OPEN"
	rivet.emit("arena.alert", { title = "BOMB IN {n}", seconds = seconds, advice = "THE BUTTON IS PRESSED — " .. where,
		sheltered = "YOU ARE IN COVER",
		exposed = state.open == 0 and "" or "WRONG BUNKER — THIS ONE STAYS OPEN TO THE BLAST. GET TO THE " .. NAMES[state.open] .. " BUNKER" })
	rivet.emit("arena.say", { text = "The button is pressed — " .. (state.open == 0 and "get to a bunker!" or "only the " .. NAMES[state.open] .. " bunker is open!") })
end

-- The doors are sealed (arena.doors' time ran out): the blast, everyone outside, and a second shock after.
function rules.sealed(e)
	if state.phase ~= "countdown" then return end
	state.phase, state.spared = "lethal", {}
	for _, id in ipairs(e.sheltered) do state.spared[id] = true end
	hold(true)
	rivet.emit("arena.sound", { name = "bomb" })
	rivet.emit("arena.effect", { kind = "nuke", at = state.at, size = RADIUS })
	rivet.emit("arena.button", { light = "off" })
	rivet.emit("arena.alert", { title = "OUTSIDE IS LETHAL  {n}", seconds = LETHAL, advice = "WAIT FOR THE ALL CLEAR", sheltered = "YOU ARE IN COVER" })
	wave(POWER)
	task.delay(1.2, wave, POWER * 0.6)
	task.delay(LETHAL, function()
		hold(false)
		rivet.emit("arena.doors", { open = true })
		rivet.emit("arena.bunkers", { open = { 1, 2 } })
		rivet.emit("arena.alert", {})
		rivet.emit("arena.say", { text = "All clear. Bunkers are open." })
		rivet.emit("arena.botGoal", { clear = true })
		arming(RECHARGE)
	end)
end

-- Only who is where: nothing here counts time.
function rules.tick(e)
	players = e.players
end

return rules
