-- What radio.luau must do, played without the game: luau tests/unit/radio.test.luau (from mods/packs), with the Luau
-- command line tool (https://github.com/luau-lang/luau/releases). The matches in tests/*.json are the game's own.
local radio = require("../../rules/packs/radio")

local function bot(id, team, x, o)
	o = o or {}
	return { id = id, team = team, name = "B" .. id, at = { x, 0, o.z or 0 }, alive = o.alive ~= false, health = o.health or 100, sees = o.sees or {} }
end
local function enemy(id, x, z) return { id = id, enemy = true, at = { x, 0, z or 0 } } end

-- Plays `world(t)`, ten looks a second as the game gives them, and keeps all that came back.
local function play(s, from, till, world)
	local log = { orders = {}, calls = {}, standing = {} }
	for n = math.floor(from * 10 + 0.5), math.floor(till * 10 + 0.5) do
		local t = n / 10
		local orders, calls = radio.think(s, t, world(t))
		for _, o in orders do
			table.insert(log.orders, { t = t, player = o.player, at = o.at })
			log.standing[o.player] = o.at
		end
		for _, c in calls do table.insert(log.calls, { t = t, team = c.team, from = c.from, kind = c.kind }) end
	end
	return log
end
local function first(log, player)
	for _, o in log.orders do if o.player == player and o.at then return o end end
	return nil
end
local function count(t) local n = 0; for _ in t do n += 1 end; return n end

local tests = {}

function tests.nobody_is_led_without_a_word()
	local log = play(radio.new("tdm"), 0, 20, function() return { bot(-1, 0, 0), bot(-2, 0, 5), bot(-3, 1, 60), bot(-4, 1, 65) } end)
	assert(#log.orders == 0 and #log.calls == 0)
end

function tests.a_mate_knows_only_after_it_has_been_noticed_and_said()
	local log = play(radio.new("tdm"), 0, 6, function() return { bot(-1, 0, 0, { sees = { enemy(-9, 40) } }), bot(-2, 0, 5) } end)
	local call, order = log.calls[1], first(log, -2)
	assert(call and call.from == -1 and call.kind == "contact")
	assert(call.t >= radio.REACT + radio.SAY - 0.05, "too soon: " .. call.t)
	assert(call.t <= radio.REACT + radio.REACT_MORE + radio.SAY + 0.25, "too late: " .. call.t)
	assert(order and order.t >= call.t and order.t <= call.t + radio.THINK + 0.05)
	assert(first(log, -1) == nil, "who sees it for itself is not led")
end

function tests.a_glimpse_too_short_to_take_in_is_not_said()
	local log = play(radio.new("tdm"), 0, 6, function(t) return { bot(-1, 0, 0, { sees = t < 0.25 and { enemy(-9, 40) } or {} }), bot(-2, 0, 5) } end)
	assert(#log.calls == 0 and #log.orders == 0)
end

function tests.what_is_told_is_where_it_was_seen_and_goes_stale()
	-- Seen at 40 for one second. It then runs off to 400, which nobody saw.
	local log = play(radio.new("tdm"), 0, 20, function(t) return { bot(-1, 0, 0, { sees = t <= 1 and { enemy(-9, 40) } or {} }), bot(-2, 0, 5) } end)
	local last = 0
	for _, o in log.orders do
		if o.at then
			assert(math.abs(o.at[1] - 40) <= radio.ROUGH + radio.SPREAD and math.abs(o.at[3]) <= radio.SPREAD + 0.01, "led to where nobody saw it")
			last = o.t
		end
	end
	assert(last > 0 and last <= 1 + radio.LIFE, "acted on old news at " .. last)
	assert(log.standing[-2] == nil, "still led at the end")
end

function tests.other_sides_hear_nothing()
	local s = radio.new("tdm")
	local log = play(s, 0, 8, function() return { bot(-1, 0, 0, { sees = { enemy(-9, 40) } }), bot(-2, 0, 5), bot(-3, 1, 20), bot(-4, 1, 22), bot(-5, 2, 30) } end)
	assert(first(log, -2) and not first(log, -3) and not first(log, -4) and not first(log, -5))
	assert(s.heard[-3] == nil and s.heard[-4] == nil and s.heard[-5] == nil)
	for _, c in log.calls do assert(c.team == 0) end
end

function tests.the_dead_neither_talk_nor_listen()
	-- Killed half-way through the call.
	local log = play(radio.new("tdm"), 0, 8, function(t) return { bot(-1, 0, 0, { alive = t < 1, sees = t < 1 and { enemy(-9, 40) } or {} }), bot(-2, 0, 5) } end)
	assert(#log.calls == 0 and #log.orders == 0, "a dead bot was heard")
	-- Dead while it is said, and back a little later.
	local s = radio.new("tdm")
	log = play(s, 0, 4, function(t) return { bot(-1, 0, 0, { sees = t < 1.5 and { enemy(-9, 40) } or {} }), bot(-2, 0, 5, { alive = t < 0.8 or t > 2.5 }), bot(-3, 0, 8) } end)
	assert(first(log, -3) and not first(log, -2), "back from the dead and it knew")
	-- Dying forgets what was heard.
	s = radio.new("tdm")
	log = play(s, 0, 3, function(t) return { bot(-1, 0, 0, { sees = t < 1.2 and { enemy(-9, 40) } or {} }), bot(-2, 0, 5, { alive = t < 2 or t > 2.4 }) } end)
	assert(first(log, -2) and log.standing[-2] == nil and s.heard[-2] == nil)
end

function tests.one_voice_at_a_time_and_no_queue_of_old_news()
	-- Eight bots see eight enemies at once.
	local s = radio.new("tdm")
	local most = 0
	local log = play(s, 0, 10, function(t)
		local all = {}
		for i = 1, 8 do table.insert(all, bot(-i, 0, i * 3, { sees = { enemy(i, 50 + i * 4) } })) end
		if s.sides[0] then most = math.max(most, #s.sides[0].queue) end
		return all
	end)
	assert(most <= radio.QUEUE, "queue of " .. most)
	for i = 2, #log.calls do
		assert(log.calls[i].t - log.calls[i - 1].t >= radio.SAY + radio.GAP - 0.11, "two at once")
	end
	assert(#log.calls >= 5 and #log.calls <= 10 / (radio.SAY + radio.GAP) + 1, #log.calls .. " calls")
	local spoke = {}
	for _, c in log.calls do
		assert(not spoke[c.from] or c.t - spoke[c.from] >= radio.REST - 0.11, "one bot kept talking")
		spoke[c.from] = c.t
	end
end

function tests.a_call_that_waited_too_long_is_dropped()
	local s = radio.new("tdm")
	-- The channel is taken for as long as a call may wait, and the second enemy is gone by then.
	radio.think(s, 0, { bot(-1, 0, 0), bot(-2, 0, 5), bot(-3, 0, 8) })
	s.sides[0].free = 4
	local log = play(s, 0.1, 9, function(t) return { bot(-1, 0, 0, { sees = t < 1.2 and { enemy(-9, 40) } or {} }), bot(-2, 0, 5), bot(-3, 0, 8) } end)
	assert(#log.calls == 0 and #log.orders == 0)
end

function tests.the_same_enemy_is_not_called_over_and_over()
	local log = play(radio.new("tdm"), 0, 8, function()
		return { bot(-1, 0, 0, { sees = { enemy(-9, 40) } }), bot(-2, 0, 2, { sees = { enemy(-9, 40) } }), bot(-3, 0, 5) }
	end)
	assert(#log.calls <= 3, #log.calls .. " calls about one enemy standing still")
end

function tests.a_pack_is_no_more_than_three_and_spreads()
	local log = play(radio.new("tdm"), 0, 3, function(t)
		local all = { bot(-1, 0, 0, { sees = { enemy(-9, 30) } }) }
		for i = 2, 8 do table.insert(all, bot(-i, 0, i)) end
		return all
	end)
	assert(count(log.standing) == radio.PACK, count(log.standing) .. " went")
	local sides = {}
	for _, at in log.standing do sides[math.sign(at[3])] = true end
	assert(count(sides) >= 2, "all by one way")
end

function tests.help_goes_before_a_contact()
	local s = radio.new("tdm")
	radio.think(s, 0, { bot(-1, 0, 0), bot(-2, 0, 1), bot(-3, 0, 2) })
	s.sides[0].free = 1.5
	local log = play(s, 0.1, 3, function(t)
		return { bot(-1, 0, 0, { sees = { enemy(-8, 30) } }), bot(-2, 0, 1, { health = 20, sees = { enemy(-9, -30) } }), bot(-3, 0, 2) }
	end)
	assert(log.calls[1].kind == "help" and log.calls[1].from == -2)
end

function tests.jobs_are_settled_at_the_start_and_even()
	local s = radio.new("tdm")
	local function world() local all = {}; for i = 1, 8 do table.insert(all, bot(-i, 0, i)) end; return all end
	play(s, 0, 0.1, world)
	local before = table.clone(s.sides[0].roles)
	local many = {}
	for _, job in before do many[job] = (many[job] or 0) + 1 end
	assert(many.lead == 2 and many.left == 2 and many.right == 2 and many.cover == 2)
	play(s, 0.2, 5, world)
	for id, job in before do assert(s.sides[0].roles[id] == job) end
	-- One leaves and another comes: nobody else changes.
	play(s, 5.1, 6, function() local all = world(); table.remove(all, 3); table.insert(all, bot(-12, 0, 0)); return all end)
	assert(s.sides[0].roles[-3] == nil and s.sides[0].roles[-12] == before[-3])
end

function tests.capture_the_flag_keeps_flag_jobs()
	local far = function(t) return { bot(-1, 0, 60, { sees = { enemy(-9, 100) } }), bot(-2, 0, 0), bot(-3, 0, 2), bot(-4, 0, 62) } end
	-- Only who is beside the fight goes, not the ones at home.
	local log = play(radio.new("ctf"), 0, 4, function(t) return t < 0.1 and { bot(-1, 0, 0), bot(-2, 0, 0), bot(-3, 0, 2), bot(-4, 0, 2) } or far(t) end)
	assert(not first(log, -2) and not first(log, -3), "left the flag for a fight across the map")
	log = play(radio.new("ctf"), 0, 4, function(t) return { bot(-1, 0, 80, { sees = { enemy(-9, 100) } }), bot(-2, 0, 0), bot(-4, 0, 82) } end)
	assert(first(log, -4), "nobody helped beside them")
	-- A carrier is never led anywhere, and with a flag out nobody is.
	local s = radio.new("ctf")
	radio.flag(s, "take", -4, 1)
	log = play(s, 0, 6, function(t) return { bot(-1, 0, 80, { sees = { enemy(-9, 100) } }), bot(-4, 0, 82), bot(-5, 0, 84) } end)
	assert(#log.calls > 0 and #log.orders == 0)
	radio.flag(s, "capture", -4, 1)
	log = play(s, 6.1, 14, function(t) return { bot(-1, 0, 80, { sees = { enemy(-9, 100) } }), bot(-4, 0, 82), bot(-5, 0, 84) } end)
	assert(first(log, -4) or first(log, -5))
end

function tests.a_flag_left_lying_is_home_again_in_time()
	local s = radio.new("ctf")
	local world = function(t) return { bot(-1, 0, 80, { sees = { enemy(-9, 100) } }), bot(-4, 0, 82), bot(-5, 0, 84) } end
	radio.think(s, 0, world())
	radio.flag(s, "take", 7, 0)
	local log = play(s, 0.1, 40, world)
	assert(#log.orders == 0, "led about while an enemy had the flag")
	radio.fell(s, 7)
	log = play(s, 40.1, 40 + radio.LIES - 0.1, world)
	assert(#log.orders == 0)
	log = play(s, 40 + radio.LIES, 85, world)
	assert(#log.orders > 0, "never came back to it")
	radio.flag(s, "take", 7, 0)
	radio.left(s, 7)
	assert(next(s.away) == nil)
end

function tests.home_is_defended_from_a_little_further()
	local s = radio.new("ctf")
	local world = function(t) return { bot(-1, 0, 0), bot(-2, 0, t < 1 and 0 or -30, { sees = t >= 1 and { enemy(-9, 12) } or {} }), bot(-3, 0, 0), bot(-4, 0, 0) } end
	local log = play(s, 0, 5, world)
	assert(s.sides[0].roles[-1] == "cover" and first(log, -1))
end

function tests.the_bomb_comes_first()
	local s = radio.new("tdm")
	local world = function() return { bot(-1, 0, 0, { sees = { enemy(-9, 40) } }), bot(-2, 0, 5) } end
	local log = play(s, 0, 3, world)
	assert(log.standing[-2])
	radio.hush(s, 10)
	log = play(s, 3.1, 9.9, world)
	assert(#log.orders == 1 and log.orders[1].player == -2 and not log.orders[1].at, "led about with a bomb coming")
	log = play(s, 10, 16, world)
	assert(first(log, -2))
end

function tests.seeing_it_yourself_ends_the_order()
	local log = play(radio.new("tdm"), 0, 3, function(t) return { bot(-1, 0, 0, { sees = { enemy(-9, 40) } }), bot(-2, 0, 5, { sees = t >= 2 and { enemy(-9, 40) } or {} }) } end)
	assert(log.standing[-2] == nil)
	for _, o in log.orders do assert(o.t < 2.05 or o.at == nil) end
end

function tests.a_new_round_starts_blank_and_the_same_round_plays_the_same()
	local world = function(t)
		local all = {}
		for i = 1, 6 do table.insert(all, bot(-i, i % 2, i * 4 + math.sin(t + i) * 6, { alive = (t + i) % 7 > 1, health = 20 + i * 12, sees = (t * 3 + i) % 5 < 3 and { enemy(-((i % 6) + 1), 30 + i) } or {} })) end
		return all
	end
	local function run() return play(radio.new("tdm"), 0, 60, world) end
	local a, b = run(), run()
	assert(#a.orders > 10 and #a.orders == #b.orders and #a.calls == #b.calls)
	for i, o in a.orders do assert(o.player == b.orders[i].player and o.t == b.orders[i].t and (o.at == nil) == (b.orders[i].at == nil)) end
end

function tests.cost_stays_small()
	local world = {}
	for i = 1, 32 do
		local sees = {}
		for k = 1, 6 do table.insert(sees, enemy(100 + (i * 5 + k) % 32, 20 + k * 4, i)) end
		table.insert(world, bot(-i, i % 2, i * 2, { sees = i % 3 == 0 and sees or {} }))
	end
	local s, most, sent = radio.new("tdm"), 0, 0
	local from = os.clock()
	for n = 0, 5999 do
		local orders = radio.think(s, n / 10, world)
		most = math.max(most, #orders)
		sent += #orders
	end
	local each = (os.clock() - from) / 6000 * 1000
	print(string.format("   32 bots: %.3f ms a look on average, %d orders at most in one, %.1f a second", each, most, sent / 600))
	assert(each < 1 and most <= 64)
end

local names = {}
for name in tests do table.insert(names, name) end
table.sort(names)
local failed = 0
for _, name in names do
	local ok, why = pcall(tests[name])
	print((if ok then "ok    " else "FAIL  ") .. name .. (if ok then "" else "  " .. tostring(why)))
	if not ok then failed += 1 end
end
print(#names - failed .. " of " .. #names .. " passed")
if failed > 0 then error("failed") end
