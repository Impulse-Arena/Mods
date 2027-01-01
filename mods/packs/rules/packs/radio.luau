--!strict
-- What a side of bots tells each other and what comes of it. No game commands here: rule.luau hands in what the game's
-- botThink reported and carries out the orders that come back, so all of this can be tested by itself (tests/unit).
--
-- The rules of it:
--   * A bot reports only an enemy it has in view itself, after a moment to react. Nothing is ever read from where
--     players really are, and what a mate is told is where the enemy was, to the nearest few metres.
--   * Each side has one channel. One bot talks at a time, a call takes time to say, and only then do mates know.
--     A call nobody got round to is dropped. A bot that dies in the middle of one is not heard.
--   * Only the living talk and listen, and only to their own side. A bot that comes back knows nothing.
--   * What was heard fades. With nothing fresh to act on a bot has no order at all, and plays as the game has it play.

export type Point = { number }
export type Seen = { id: number, enemy: boolean, at: Point }
export type Bot = { id: number, name: string?, team: number, at: Point, alive: boolean, health: number, sees: { Seen } }
export type Order = { player: number, at: Point? }
type Notice = { first: number, last: number }
type Call = { from: number, kind: string, enemy: number, at: Point, seen: number }
type Contact = { at: Point, seen: number, help: boolean }
type Side = {
	queue: { Call }, air: Call?, done: number, free: number, next: number, planned: boolean,
	said: { [number]: { time: number, at: Point } }, spoke: { [number]: number },
	roles: { [number]: string }, home: Point?, ordered: { [number]: boolean },
}
export type State = { ctf: boolean, sides: { [number]: Side }, notices: { [number]: { [number]: Notice } },
	heard: { [number]: { [number]: Contact } }, carrying: { [number]: number }, away: { [number]: number }, time: number, quiet: number, count: number }
export type Heard = { team: number, from: number, kind: string }

local radio = {}

radio.REACT, radio.REACT_MORE = 0.35, 0.45  -- seconds before a sighting is worth a word: least, and how much longer at most
radio.SAY, radio.GAP = 0.9, 0.3             -- seconds a call takes, and of silence after it
radio.WAIT = 2                              -- seconds a call may wait for the channel before it is old news
radio.QUEUE = 3                             -- calls waiting on one side at most
radio.REST = 3                              -- seconds before the same bot talks again
radio.AGAIN, radio.MOVED = 4, 12            -- seconds, or metres moved, before the same enemy is called again
radio.LIFE = 6                              -- seconds a report is worth acting on, from when the enemy was seen
radio.HURT = 40                             -- health under which a bot in a fight asks for help
radio.THINK = 0.5                           -- seconds between a side's decisions
radio.ROUGH = 3                             -- metres a report is rounded to
radio.SPREAD = 5                            -- metres to either side the wings come in at
radio.PACK = 3                              -- bots that go to one enemy at most
-- How far a job goes to answer a call. In capture the flag nobody leaves their flag job for a fight further off.
radio.REACH = { lead = 70, left = 70, right = 70, cover = 35 }
radio.LIES = 32                             -- seconds after which a flag left lying is home again, and a little
radio.NEAR, radio.GUARD = 25, 45            -- capture the flag: anyone, and one at home to a call by their own base
local TDM = { "lead", "left", "right", "cover" }
local CTF = { "cover", "lead", "left", "right" }

local function flat(a: Point, b: Point): number
	local x, z = a[1] - b[1], a[3] - b[3]
	return math.sqrt(x * x + z * z)
end
local function far(a: Point, b: Point): number
	local d, y = flat(a, b), a[2] - b[2]
	return math.sqrt(d * d + y * y)
end
local function rough(v: number): number return math.floor(v / radio.ROUGH + 0.5) * radio.ROUGH end
-- The same bots seeing the same things say the same things: how quick each is comes from who it is, not from chance.
local function pace(id: number, n: number): number return ((id * 37 + n * 61) % 101) / 101 end

function radio.new(mode: string?): State
	return { ctf = mode == "ctf", sides = {}, notices = {}, heard = {}, carrying = {}, away = {}, time = 0, quiet = 0, count = 0 }
end

-- The game tells everyone about flags: a bot with one has its own work, and so has a side whose flag is out.
function radio.flag(s: State, action: string, player: number, flag: number)
	if action == "take" then
		s.carrying[player], s.away[flag] = flag, math.huge
	else
		for id, held in pairs(s.carrying) do if held == flag then s.carrying[id] = nil end end
		s.away[flag] = nil
	end
end
-- Whoever had a flag died. It lies there until someone has it or it goes home by itself, which nobody announces.
function radio.fell(s: State, player: number)
	local flag = s.carrying[player]
	if flag then s.carrying[player], s.away[flag] = nil, s.time + radio.LIES end
end
-- Whoever had a flag left the match: the game puts it back at once.
function radio.left(s: State, player: number)
	local flag = s.carrying[player]
	if flag then s.carrying[player], s.away[flag] = nil, nil end
end

-- Something bigger than a fight is on (the map's bomb): nobody is sent anywhere until it is over.
function radio.hush(s: State, till: number) s.quiet = math.max(s.quiet, till) end

local function side(s: State, team: number): Side
	local found = s.sides[team]
	if found then return found end
	local made: Side = { queue = {}, air = nil, done = 0, free = 0, next = 0, planned = false,
		said = {}, spoke = {}, roles = {}, home = nil, ordered = {} }
	s.sides[team] = made
	return made
end

-- Who does what, settled as the round starts and kept. Anyone who comes later takes the job fewest have.
local function plan(s: State, c: Side, bots: { Bot })
	local jobs = if s.ctf then CTF else TDM
	local many: { [string]: number } = {}
	local here: { [number]: boolean } = {}
	for _, b in ipairs(bots) do here[b.id] = true end
	for id in pairs(c.roles) do if not here[id] then c.roles[id] = nil end end
	for _, job in pairs(c.roles) do many[job] = (many[job] or 0) + 1 end
	for _, b in ipairs(bots) do
		if not c.roles[b.id] then
			local best = jobs[1]
			for _, job in ipairs(jobs) do if (many[job] or 0) < (many[best] or 0) then best = job end end
			c.roles[b.id] = best
			many[best] = (many[best] or 0) + 1
		end
	end
	if not c.planned then
		c.planned = true
		local x, y, z, n = 0, 0, 0, 0
		for _, b in ipairs(bots) do if b.alive then x += b.at[1]; y += b.at[2]; z += b.at[3]; n += 1 end end
		-- Where a side starts is its own end of the map.
		if n > 0 then c.home = { x / n, y / n, z / n } end
	end
end

-- A bot with an enemy in view says so, once it has taken it in and if there is anything new in it.
local function look(s: State, c: Side, b: Bot, time: number)
	local mine = s.notices[b.id] or {}
	s.notices[b.id] = mine
	for id, n in pairs(mine) do if time - n.last > 1 then (mine :: any)[id] = nil end end
	for _, e in ipairs(b.sees) do
		if e.enemy then
			local n = mine[e.id]
			if not n then
				s.count += 1
				n = { first = time + radio.REACT + radio.REACT_MORE * pace(b.id, s.count), last = time }
				mine[e.id] = n
			end
			n.last = time
			local before = c.said[e.id]
			local news = before == nil or time - before.time >= radio.AGAIN or far(before.at, e.at) >= radio.MOVED
			local waiting = c.air ~= nil and c.air.enemy == e.id
			for _, q in ipairs(c.queue) do waiting = waiting or q.enemy == e.id or q.from == b.id end
			if time >= n.first and news and not waiting and #c.queue < radio.QUEUE
				and time - (c.spoke[b.id] or -radio.REST) >= radio.REST then
				local call = { from = b.id, kind = if b.health < radio.HURT then "help" else "contact", enemy = e.id,
					at = { rough(e.at[1]), e.at[2], rough(e.at[3]) }, seen = time }
				if call.kind == "help" then table.insert(c.queue, 1, call) else table.insert(c.queue, call) end
			end
		end
	end
end

-- The channel: ends the call being said, and lets the next one start.
local function talk(s: State, c: Side, bots: { Bot }, living: { [number]: Bot }, time: number, out: { Heard })
	local air = c.air
	if air and not living[air.from] then
		c.air, air = nil, nil
		c.free = time + radio.GAP
	end
	if air and time >= c.done then
		for _, b in ipairs(bots) do
			if b.alive and b.id ~= air.from then
				local known = s.heard[b.id] or {}
				s.heard[b.id] = known
				known[air.enemy] = { at = air.at, seen = air.seen, help = air.kind == "help" }
			end
		end
		table.insert(out, { team = bots[1].team, from = air.from, kind = air.kind })
		c.air = nil
		c.free = c.done + radio.GAP
	end
	while not c.air and time >= c.free and #c.queue > 0 do
		local call = table.remove(c.queue, 1) :: Call
		if living[call.from] and time - call.seen <= radio.WAIT then
			c.air, c.done = call, time + radio.SAY
			c.said[call.enemy] = { time = time, at = call.at }
			c.spoke[call.from] = time
		end
	end
end

local function reach(s: State, c: Side, b: Bot, at: Point): number
	local job = c.roles[b.id] or "lead"
	if not s.ctf then return (radio.REACH :: { [string]: number })[job] end
	if job == "cover" and c.home and flat(c.home, at) < radio.GUARD then return radio.GUARD end
	return radio.NEAR
end

-- Who goes where. A bot weighs only what it has heard itself, and one with a fight or a flag of its own is left alone.
local function decide(s: State, c: Side, team: number, bots: { Bot }, time: number, orders: { Order })
	local ids: { number } = {}
	local fresh: { [number]: Contact } = {}
	local idle: { Bot } = {}
	-- A flag of either side's out of its base: the game's own flag jobs (escort, recover) know better.
	local flags = false
	for _, till in pairs(s.away) do flags = flags or time < till end
	for _, b in ipairs(bots) do
		local known = s.heard[b.id]
		if known then for id, k in pairs(known) do if time - k.seen >= radio.LIFE then known[id] = nil end end end
		local busy = not b.alive or s.carrying[b.id] ~= nil or flags or time < s.quiet
		for _, e in ipairs(b.sees) do busy = busy or e.enemy end
		if not busy and known then
			for id, k in pairs(known) do
				if flat(b.at, k.at) < 3 then
					-- Been there, and nobody is.
					known[id] = nil
				elseif not fresh[id] or k.seen > fresh[id].seen then
					if not fresh[id] then table.insert(ids, id) end
					fresh[id] = k
				end
			end
			table.insert(idle, b)
		end
	end
	table.sort(ids, function(a, b)
		local x: Contact, y: Contact = fresh[a], fresh[b]
		if x.help ~= y.help then return x.help end
		if x.seen ~= y.seen then return x.seen > y.seen end
		return a < b
	end)
	local sent: { [number]: boolean } = {}
	for _, id in ipairs(ids) do
		for _ = 1, radio.PACK do
			local best: Bot?, least = nil, math.huge
			for _, b in ipairs(idle) do
				local known = (s.heard[b.id] or {})[id]
				if known and not sent[b.id] then
					local d = far(b.at, known.at)
					if d < reach(s, c, b, known.at) and (d < least or (d == least and best and b.id > best.id)) then best, least = b, d end
				end
			end
			if not best then break end
			local at, job = s.heard[best.id][id].at, c.roles[best.id]
			sent[best.id] = true
			local to = { at[1], at[2], at[3] }
			local d = flat(best.at, at)
			if (job == "left" or job == "right") and d > radio.SPREAD * 2 then
				local k = radio.SPREAD / d * (if job == "left" then 1 else -1)
				to[1] += (at[3] - best.at[3]) * k
				to[3] -= (at[1] - best.at[1]) * k
			end
			table.insert(orders, { player = best.id, at = to })
		end
	end
	for id in pairs(c.ordered) do if not sent[id] then table.insert(orders, { player = id }) end end
	c.ordered = sent
end

-- One look round, ten times a second. Back come the orders that changed or need saying again (no `at`: no order any
-- more), and the calls that were heard in full.
function radio.think(s: State, time: number, bots: { Bot }): ({ Order }, { Heard })
	local orders: { Order }, out: { Heard } = {}, {}
	s.time = time
	local sides: { [number]: { Bot } } = {}
	local teams: { number } = {}
	local present: { [number]: Bot } = {}
	for _, b in ipairs(bots) do
		present[b.id] = b
		if b.team >= 0 then
			if not sides[b.team] then sides[b.team] = {}; table.insert(teams, b.team) end
			table.insert(sides[b.team], b)
		end
		if not b.alive then
			s.notices[b.id], s.heard[b.id] = nil, nil
			radio.fell(s, b.id)
		end
	end
	for id in pairs(s.notices) do if not present[id] then s.notices[id] = nil end end
	for id in pairs(s.heard) do if not present[id] then s.heard[id] = nil end end
	table.sort(teams)
	for _, team in ipairs(teams) do
		local c, mates = side(s, team), sides[team]
		table.sort(mates, function(a, b) return a.id > b.id end)
		local living: { [number]: Bot } = {}
		for _, b in ipairs(mates) do if b.alive then living[b.id] = b end end
		for id in pairs(c.ordered) do
			local b = living[id]
			local stop = b == nil or time < s.quiet
			if b then for _, e in ipairs(b.sees) do stop = stop or e.enemy end end
			-- Seen for itself: the fight is its own from here on.
			if stop then
				c.ordered[id] = nil
				if present[id] and present[id].team == team then table.insert(orders, { player = id }) end
			end
		end
		for _, b in ipairs(mates) do if b.alive then look(s, c, b, time) end end
		talk(s, c, mates, living, time, out)
		if time >= c.next then
			c.next = time + radio.THINK
			plan(s, c, mates)
			decide(s, c, team, mates, time, orders)
		end
	end
	return orders, out
end

return radio
