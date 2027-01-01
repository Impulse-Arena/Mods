--!strict
-- Impulse Arena's Luau API, version 1. Written by tools/creator-api.py in the game's repository. Changes made here are lost.
-- Put this file beside your script and name it in the script's modules: {"arena": "arena.luau"}.
-- Every command still has to be in the script's uses. How to set it up: API.md.

--- A place or a direction: {x, y, z} in metres, y up, less than 2 km from the middle of the map.
export type Point = {number}
--- {red, green, blue}, each 0 to 1. Above 1 glows where a command allows it.
export type Colour = {number}
--- A named box of the map.
export type Volume = {
	--- What `arena.zone` and `arena.botGoal` call it.
	name: string,
	--- Its smallest corner.
	min: Point,
	--- Its largest.
	max: Point,
}
--- A gun of this match.
export type Gun = {
	--- What commands call it.
	id: string,
	--- What players call it.
	title: string,
	--- "rocket", "rail", "guided" or "melee", for a gun that is one of those. rivet.null when there is none.
	role: string?,
	--- Its place from weakest to strongest.
	power: number,
}
--- Somebody in the match.
export type Player = {
	--- Their id: less than 0 for a bot.
	id: number,
	--- Their name.
	name: string,
	--- Their side from 0, or -1 for none.
	team: number,
	--- Whether they are a bot.
	bot: boolean,
	--- Whether they only watch.
	spectator: boolean,
	--- In play and not dead.
	alive: boolean,
	--- Their feet.
	at: Point,
	--- The way they look, one metre long.
	aim: Point,
	--- Points of health.
	health: number,
	--- Points of armour.
	armour: number,
	--- The gun in hand. rivet.null when there is none.
	gun: string?,
	--- Rounds left in it.
	ammo: number,
	--- This match.
	kills: number,
	--- This match.
	deaths: number,
	--- Their own score: flags, or what `arena.score` gave them.
	score: number,
	--- By `arena.freeze`.
	frozen: boolean,
	--- In a shelter that takes people in.
	sheltered: boolean,
}
--- One of the scripts' items.
export type ItemState = {
	--- Its id.
	id: string,
	--- Where it is.
	at: Point,
	--- Who carries it, or 0.
	carrier: number,
}
--- One of the scripts' boulders.
export type RockState = {
	--- Its id.
	id: string,
	--- Where it is.
	at: Point,
	--- Metres a second.
	velocity: Point,
	--- Metres.
	radius: number,
}
--- Somebody a bot can see now.
export type Seen = {
	--- Who.
	id: number,
	--- Their side.
	team: number,
	--- Whether the bot fights them.
	enemy: boolean,
	--- Their feet.
	at: Point,
	--- Points of health.
	health: number,
}
--- Somebody a bot remembers seeing or hearing.
export type Known = {
	--- Who.
	id: number,
	--- Whether the bot fights them.
	enemy: boolean,
	--- Where they were.
	at: Point,
	--- How long ago: smaller is fresher.
	age: number,
}
--- A mark one of the bot's side has made.
export type Ping = {
	--- Whose it is.
	from: number,
	--- What it marks.
	kind: "place" | "enemy" | "ownflag" | "enemyflag" | "vehicle" | "ride" | "point",
	--- Where.
	at: Point,
	--- The player it is on, or 0.
	target: number,
	--- How long ago: smaller is fresher.
	age: number,
}
--- A bot you control part of.
export type Bot = {
	--- Its id, less than 0.
	id: number,
	--- Its name.
	name: string,
	--- Its side from 0, or -1 for none.
	team: number,
	--- Its feet.
	at: Point,
	--- Whether it is alive.
	alive: boolean,
	--- Points of health.
	health: number,
	--- Which way it faces, in degrees.
	yaw: number,
	--- How far up it looks, in degrees.
	pitch: number,
	--- Whether it stands on something.
	grounded: boolean,
	--- The gun in hand. rivet.null when there is none.
	gun: string?,
	--- Rounds left in it.
	ammo: number,
	--- Where it is going. rivet.null when there is none.
	goal: Point?,
	--- Within a metre and a half of it.
	arrived: boolean,
	--- The parts you control.
	controls: {string},
	--- Its personality's id. Needs a game newer than build 156.
	personality: string?,
	--- "easy", "medium", "hard" or "dynamic". Needs a game newer than build 156.
	level: string?,
	--- Who it is fighting, or 0.
	target: number?,
	--- Who it can see now.
	sees: {Seen}?,
	--- Who it remembers.
	knows: {Known}?,
	--- What its side has marked.
	pings: {Ping}?,
}
--- The match begins. Called once, before anything else: make your zones and items here.
export type Start = {
	--- "deathmatch", "tdm", "ctf", "script" and so on.
	mode: string,
	--- "SCRIPTED" in a scripted match, otherwise empty.
	title: string,
	--- How many sides there are, or 0.
	teams: number,
	--- Whether `arena.score` with a team and `arena.win` work.
	scores: boolean,
	--- The score to reach in a scripted match, otherwise 0.
	limit: number,
	--- How long the match is.
	seconds: number,
	--- The ids of the mutators in play.
	modifiers: {string},
	--- Your mod's server settings, by id.
	settings: {[string]: string},
	--- The boxes the map names.
	volumes: {Volume},
	--- The guns of this match.
	guns: {Gun},
}
--- Ten times a second during play, with everything as it stands.
export type Tick = {
	--- Seconds since the match began.
	time: number,
	--- Seconds left.
	remaining: number,
	--- How many sides there are, or 0.
	teams: number,
	--- Each side's score. In Luau side 0 is `scores[1]`.
	scores: {number},
	--- Everyone, spectators included.
	players: {Player},
	--- Items that are on.
	items: {ItemState},
	--- Boulders that are on.
	rocks: {RockState},
}
--- Time ran out in a match your script scores (`arena.scoring`). Name a winner now with `arena.winner`, or the highest score wins.
export type TimeUp = {}
--- Something happened to a flag in CAPTURE THE FLAG.
export type Flag = {
	--- What.
	action: "take" | "return" | "capture",
	--- Who did it.
	player: number,
	--- Their side.
	team: number,
	--- Whose flag.
	flagTeam: number,
}
--- A person joined. Not called for bots.
export type PlayerJoined = {
	--- Who.
	player: number,
	--- Their side.
	team: number,
	--- Whether they only watch for now.
	spectator: boolean,
}
--- A person left. Forget what you kept under their id: the next person may be given it.
export type PlayerLeft = {
	--- Who.
	player: number,
	--- Their side.
	team: number,
	--- Whether they only watched.
	spectator: boolean,
}
--- Somebody came into play. A bot your script adds can be told of twice.
export type Spawn = {
	--- Who.
	player: number,
	--- Their side.
	team: number,
	--- Whether they are a bot.
	bot: boolean,
	--- Where, for a bot your script added.
	at: Point?,
}
--- A living player on foot pressed USE. Compare `at` with where your thing is to make a shop, a lever or a grab.
export type Use = {
	--- Who.
	player: number,
	--- Their side.
	team: number,
	--- Their feet.
	at: Point,
	--- The way they look.
	aim: Point,
	--- A trigger of the map already answered it.
	taken: boolean,
}
--- Somebody is about to be hurt. Answer with `arena.damage` to change how much. Scripts are asked in turn, each after the one before.
export type Damage = {
	--- Who is hit.
	victim: number,
	--- Who did it, or 0.
	attacker: number,
	--- The victim's side.
	team: number,
	--- The attacker's side, or -1.
	attackerTeam: number,
	--- Points it will take.
	amount: number,
	--- The word for it in the feed.
	how: string,
	--- Whether it hit the head.
	head: boolean,
}
--- Somebody is dying. Answer with `arena.death` to change how it looks. Use `kill` to count deaths.
export type Death = {
	--- Who.
	victim: number,
	--- Who did it, or 0.
	killer: number,
	--- The same as `killer`.
	instigator: number,
	--- How it will look.
	kind: "shot" | "explosion" | "behead" | "void" | "fire" | "vehicle" | "fall" | "outofbounds" | "burn" | "crushed" | "drowned" | "impale",
	--- Whether the body will burst.
	burst: boolean,
	--- The word for it in the feed.
	how: string,
	--- Where.
	at: Point,
	--- How the body flies, metres a second.
	velocity: Point,
	--- How fast that is.
	speed: number,
	--- Which way, one metre long.
	direction: Point,
}
--- Somebody died, however it happened.
export type Kill = {
	--- Who.
	victim: number,
	--- Who did it, or 0 for nobody else.
	killer: number,
	--- The victim's side.
	team: number,
	--- The killer's side, or -1.
	killerTeam: number,
	--- The word for it in the feed.
	how: string,
	--- Where.
	at: Point,
}
--- Somebody killed somebody else. `kill` is called as well.
export type Frag = {
	--- Who did it.
	killer: number,
	--- Who died.
	victim: number,
	--- The word for it in the feed.
	how: string,
}
--- Somebody fired.
export type Fired = {
	--- Who.
	player: number,
	--- With what. rivet.null when there is none.
	gun: string?,
	--- From where.
	at: Point,
	--- Which way, one metre long.
	direction: Point,
}
--- A target of yours was shot.
export type TargetHit = {
	--- Its id.
	target: string,
	--- Who.
	player: number,
	--- Points the shot is worth, at least 1.
	amount: number,
	--- With what. rivet.null when there is none.
	gun: string?,
	--- Where it hit.
	at: Point,
	--- Metres from the shooter's eye to where the target belongs.
	distance: number,
}
--- Somebody's air blast reached a target of yours. Nothing happens to it by itself.
export type TargetBlast = {
	--- Its id.
	target: string,
	--- Who.
	player: number,
}
--- A living player came into a zone.
export type Zone = {
	--- Its id.
	zone: string,
	--- Who.
	player: number,
	--- Their side.
	team: number,
	--- Their name.
	name: string,
}
--- A player left a zone, died in it, or left the match from it.
export type ZoneExit = {
	--- Its id.
	zone: string,
	--- Who.
	player: number,
	--- Their side.
	team: number,
	--- Their name.
	name: string,
}
--- Somebody picked up an item of a script's.
export type Pickup = {
	--- Its id.
	item: string,
	--- Who.
	player: number,
	--- Their side.
	team: number,
}
--- An item was dropped.
export type Drop = {
	--- Its id.
	item: string,
	--- Who had it.
	player: number,
	--- They died, left the match, or `arena.drop` did it.
	how: "died" | "left" | "script",
	--- Where.
	at: Point,
}
--- An item fell out of the map. It still exists: put it back with `arena.moveObject`.
export type ItemLost = {
	--- Its id.
	item: string,
}
--- Somebody took one of the map's power-ups.
export type Powerup = {
	--- Who.
	player: number,
	--- Their side.
	team: number,
	--- Which, as `arena.powerup` calls it.
	kind: string,
	--- The map's own name for that pickup, or empty.
	tag: string,
	--- How long it lasts.
	seconds: number,
	--- How strong it is.
	strength: number,
	--- The map left it to you: the game gave nothing.
	scripted: boolean,
	--- Where.
	at: Point,
}
--- A Trigger with a name was set off.
export type Trigger = {
	--- Its name.
	trigger: string,
	--- Who, or 0 for a clock, a script or another trigger.
	player: number,
	--- Their side, or -1.
	team: number,
	--- Its middle.
	at: Point,
}
--- A Mover with a name began to open, came to rest, was hit or broke.
export type Mover = {
	--- Its name.
	mover: string,
	--- What happened.
	state: "opening" | "closed" | "hit" | "broken",
	--- Where. Not for "closed".
	at: Point?,
	--- Who, for "hit" and "broken".
	player: number?,
	--- What it has left, for "hit" and "broken".
	health: number?,
}
--- A boulder fell out of the map or was two minutes old.
export type RockGone = {
	--- Its id.
	rock: string,
}
--- A boulder ran somebody over. `kill` is called as well.
export type Crushed = {
	--- Its id.
	rock: string,
	--- Who.
	player: number,
	--- Their side.
	team: number,
}
--- Ten times a second, just before `tick`, while you control part of a bot (`arena.botControl`).
export type BotThink = {
	--- Seconds since the match began.
	time: number,
	--- Each bot you control part of.
	bots: {Bot},
}
--- Somebody stepped on the map's button.
export type Press = {
	--- Who.
	player: number,
	--- Seconds since the match began.
	time: number,
	--- Where the button is.
	at: Point,
}
--- The shelters' doors have shut.
export type Sealed = {
	--- The living players inside.
	sheltered: {number},
}
--- What arena.timer takes.
export type TimerFields = {
	--- Time left from now. 1 to 3600, or an error.
	seconds: number,
}
--- What arena.scoring takes.
export type ScoringFields = {
	--- The heading of the score's column. Shown in capitals. Up to 12 characters.
	title: string,
}
--- What arena.score takes.
export type ScoreFields = {
	--- 0 or 1.
	team: number?,
	--- Whose score, in place of a side's.
	player: number?,
	--- How many to add, a whole number. Less than 0 takes away. At most 100 at a time for a side. Default: 1.
	points: number?,
	--- With `player`: the new score, in place of `points`.
	total: number?,
}
--- What arena.win takes.
export type WinFields = {
	--- 0 or 1.
	team: number,
}
--- What arena.winner takes.
export type WinnerFields = {
	--- Who won.
	player: number?,
	--- Which side won, from 0.
	team: number?,
}
--- What arena.reset takes.
export type ResetFields = {}
--- What arena.ring takes.
export type RingFields = {
	--- Metres. 0 to 2000.
	radius: number,
	--- Its middle. Default: the middle of the map.
	centre: Point?,
	--- The radius it closes or opens to. 0 to 2000. Default: stays as it is.
	to: number?,
	--- How long that takes. 0 to 3600. Default: 0.
	seconds: number?,
	--- Points a second outside it. 0 to 200. Default: 10.
	damage: number?,
}
--- What arena.setTeam takes.
export type SetTeamFields = {
	--- Who.
	player: number,
	--- A side this match has, from 0.
	team: number,
}
--- What arena.stats takes.
export type StatsFields = {
	--- One player.
	player: number?,
	--- A whole side.
	team: number?,
	--- Times the usual speed. At once. 0.2 to 3.
	speed: number?,
	--- Times the usual weight. At once. 0.1 to 3.
	gravity: number?,
	--- What they spawn with, a whole number. From their next spawn. 1 to 500.
	health: number?,
}
--- What arena.respawn takes.
export type RespawnFields = {
	--- Who.
	player: number,
	--- `false` keeps them out until you allow it again. Default: true.
	allowed: boolean?,
	--- For somebody dead now: how long until they are back. Ignored with one life a round. 0 to 60.
	seconds: number?,
}
--- What arena.freeze takes.
export type FreezeFields = {
	--- Who.
	player: number,
	--- Anything but `true` frees them.
	on: boolean,
}
--- What arena.mark takes.
export type MarkFields = {
	--- Who.
	player: number,
	--- Anything but `true` takes it off.
	on: boolean,
}
--- What arena.place takes.
export type PlaceFields = {
	--- Who.
	player: number,
	--- Where their feet go. Nothing checks that there is room.
	at: Point,
}
--- What arena.teleport takes.
export type TeleportFields = {
	--- Who.
	player: number,
	--- Where their feet go. Nothing checks that there is room.
	to: Point,
	--- Which way they face, in degrees. Default: the way they look.
	yaw: number?,
	--- Metres a second they come out with, the way they face. 0 to 30. Default: 0.
	speed: number?,
}
--- What arena.push takes.
export type PushFields = {
	--- Who.
	player: number,
	--- Metres a second, 60 at most.
	velocity: Point,
	--- Adds to the speed they have. Otherwise it takes its place. Default: false.
	add: boolean?,
	--- Who has the credit if the fall kills them.
	by: number?,
}
--- What arena.hurt takes.
export type HurtFields = {
	--- Who.
	player: number,
	--- Points. 1 to 1000, or an error.
	amount: number,
	--- Who has the credit. The match's rules on hurting your own side then apply.
	by: number?,
	--- The word in the feed, such as "mined". Up to 40 characters. Default: hurt.
	how: string?,
}
--- What arena.heal takes.
export type HealFields = {
	--- Who.
	player: number,
	--- Points of health. Give this or `armour`, or both. 0 to 500. Default: 0.
	health: number?,
	--- Points of armour. 0 to 500. Default: 0.
	armour: number?,
	--- The most either is filled to. 1 to 500. Default: 100.
	cap: number?,
}
--- What arena.kill takes.
export type KillFields = {
	--- Who.
	player: number,
	--- Who has the credit.
	by: number?,
	--- The words in the feed. Up to 40 characters. Default: killed, or was taken with nobody to credit.
	how: string?,
	--- Seconds until they are back. 0 is the match's own. 0 to 60, or an error. Default: 0.
	respawn: number?,
	--- How the body flies, metres a second, 60 at most.
	velocity: Point?,
	--- The body bursts. Default: false.
	gib: boolean?,
}
--- What arena.blast takes.
export type BlastFields = {
	--- Where.
	at: Point,
	--- Metres. 0.5 to 40. Default: 5.
	radius: number?,
	--- Points in the middle. 0 to 1000. Default: 80.
	damage: number?,
	--- How hard it throws. 0 to 5. Default: 1.
	push: number?,
	--- Who has the credit. The match's rules on hurting your own side then apply.
	by: number?,
	--- The word in the feed. Up to 40 characters. Default: blasted.
	how: string?,
	--- Leaves out the explosion's picture and sound. Default: false.
	quiet: boolean?,
}
--- What arena.damage takes.
export type DamageFields = {
	--- 0 stops the hit. 0 to 100000. Default: as it was.
	amount: number?,
}
--- What arena.death takes.
export type DeathFields = {
	--- What it looks like.
	kind: "shot" | "explosion" | "behead" | "void" | "fire" | "vehicle" | "fall" | "outofbounds" | "burn" | "crushed" | "drowned" | "impale",
	--- Whether the body bursts. Default: as it was.
	burst: boolean?,
}
--- What arena.loadout takes.
export type LoadoutFields = {
	--- One player.
	player: number?,
	--- A whole side.
	team: number?,
	--- The guns they may have. An empty list leaves them none.
	guns: {string},
	--- A list: the guns they spawn with. One name: the gun in hand, if it is one they hold. Default: the first gun.
	start: (string | {string})?,
}
--- What arena.give takes.
export type GiveFields = {
	--- Who.
	player: number,
	--- The guns to add.
	guns: {string},
	--- The one to have in hand.
	start: string?,
}
--- What arena.powerup takes.
export type PowerupFields = {
	--- Who.
	player: number,
	--- Which.
	kind: "haste" | "jump-boots" | "gravity" | "overcharge" | "quad" | "double" | "berserk" | "regeneration" | "vampire" | "invulnerability" | "invisibility" | "teleporter",
	--- How long. 0 takes it off. 0 to 250, or an error. Default: the power-up's own.
	seconds: number?,
	--- How strong, such as 2 for twice the speed. 0 to 12, or an error. Default: the power-up's own.
	strength: number?,
}
--- What arena.spawnWeapon takes.
export type SpawnWeaponFields = {
	--- Which gun.
	gun: string,
	--- Where.
	at: Point,
	--- Seconds until it is back after somebody took it. 0 to 3600, or an error. Default: 20.
	respawn: number?,
	--- Seconds before it is first there. 0 to 3600, or an error. Default: 0.
	initialDelay: number?,
	--- Rounds in it, a whole number. 1 to 32767, or an error. Default: the gun's own.
	amount: number?,
	--- The most rounds it fills the gun to: 0 is the gun's own, -1 is no limit. Default: 0.
	max: number?,
	--- Hides it until `arena.setEnabled` with kind "pickup" and this id. Up to 64 characters.
	triggerId: string?,
	--- Somebody in a vehicle can take it too. Default: false.
	vehiclePickup: boolean?,
}
--- What arena.message takes.
export type MessageFields = {
	--- What it says. Up to 120 characters.
	text: string?,
	--- How long it stays. 0.5 to 30. Default: 3.
	seconds: number?,
	--- Only this person. A bot is an error.
	player: number?,
	--- Only this side.
	team: number?,
}
--- What arena.readout takes.
export type ReadoutFields = {
	--- Two lines at most, with \n between them. Up to 160 characters.
	text: string?,
	--- Only this person. A bot is an error.
	player: number?,
	--- Only this side.
	team: number?,
}
--- What arena.status takes.
export type StatusFields = {
	--- `{n}` in it counts the seconds down. Up to 90 characters.
	text: string?,
	--- Where the countdown starts. The line stays after 0. 0 to 3600. Default: 0.
	seconds: number?,
}
--- What arena.alert takes.
export type AlertFields = {
	--- `{n}` in it counts the seconds down. Up to 60 characters.
	title: string?,
	--- Where the countdown starts. 0 to 3600. Default: 0.
	seconds: number?,
	--- A line for everyone. Up to 130 characters.
	advice: string?,
	--- The line for people in an open shelter. Up to 130 characters.
	sheltered: string?,
	--- The line for everyone else. Up to 130 characters.
	exposed: string?,
}
--- What arena.say takes.
export type SayFields = {
	--- What it says. Up to 120 characters.
	text: string,
}
--- What arena.label takes.
export type LabelFields = {
	--- Your name for it. Up to 32 characters.
	id: string,
	--- Where.
	at: Point,
	--- What it says. Up to 40 characters.
	text: string,
}
--- What arena.removeLabel takes.
export type RemoveLabelFields = {
	--- Its id. Up to 32 characters.
	id: string,
}
--- What arena.sound takes.
export type SoundFields = {
	--- One of the game's cues, such as "alarm", "siren" or "count3", or a .ogg or .wav your map or mod carries. Up to 120 characters.
	name: string,
	--- Where it comes from. Default: everywhere.
	at: Point?,
	--- How loud. 0 to 4. Default: 1.
	volume: number?,
}
--- What arena.effect takes.
export type EffectFields = {
	--- Which.
	kind: "explosion" | "nuke" | "steam" | "smoke" | "sparks" | "embers" | "fire" | "dust" | "drips" | "snow",
	--- Where.
	at: Point,
	--- 1 to 200 for an explosion or a nuke, 30 if left out. 0.1 to 10 for the others, 1 if left out.
	size: number?,
	--- A nuke's only: how hard it shakes the view. Left out, it goes by distance. 0 to 4.
	shake: number?,
}
--- What arena.highlight takes.
export type HighlightFields = {
	--- Whose play it is.
	player: number,
	--- What it is called. Shown in capitals. Up to 32 characters.
	title: string,
	--- How good it was, a whole number. More is likelier to be chosen. 1 to 1000, or an error.
	points: number,
	--- Where it happened. Default: where they are.
	at: Point?,
	--- Counts in place of what the game would give the play. Otherwise it is added. Default: false.
	replace: boolean?,
}
--- What arena.shot takes.
export type ShotFields = {
	--- The middle of what to show.
	at: Point,
	--- How much to show, in metres. 0.5 to 200, or an error.
	radius: number,
	--- For how long. 0.2 to 10, or an error.
	seconds: number,
	--- How fast what it shows spreads, metres a second. 0 to 200, or an error. Default: 0.
	speed: number?,
}
--- What arena.zone takes.
export type ZoneFields = {
	--- Your name for it, which the callbacks say. Up to 64 characters.
	id: string,
	--- The corner with the smallest x, y and z.
	min: Point?,
	--- The corner with the largest.
	max: Point?,
	--- The name of a Volume placed in the Arena Editor, or a shelter's room from `start`.
	volume: string?,
	--- Other scripts may change it. Default: false.
	shared: boolean?,
}
--- What arena.removeZone takes.
export type RemoveZoneFields = {
	--- Its id. One that is not there is no error. Up to 64 characters.
	id: string,
}
--- What arena.item takes.
export type ItemFields = {
	--- Your name for it. Up to 64 characters.
	id: string,
	--- Where.
	at: Point,
	--- A .obj or .glb of your map or mod. Give this or `appearance`, not both. Up to 128 characters.
	model: string?,
	--- The look of one of the game's own pickups. "football" is a real Nuclear Football: it rolls, is blasted about and cannot be carried.
	appearance: ("health" | "medium" | "mega" | "plate" | "plates" | "heavy-plates" | "helmet" | "shield" | "shield-hollow" | "shield-inset" | "shield-split" | "shield-chevron" | "shield-chevrons" | "shield-solid" | "invisibility" | "quad" | "double" | "haste" | "regeneration" | "vampire" | "jump-boots" | "berserk" | "invulnerability" | "ammo" | "overcharge" | "gravity" | "teleporter" | "football")?,
	--- Metres across. 0.1 to 3. Default: 0.6.
	size: number?,
	--- Each part 0 to 4. Default: orange.
	colour: Colour?,
	--- Whoever touches it picks it up. With `false` only `arena.carry` does. Default: true.
	takes: boolean?,
	--- Other scripts may change it. Default: false.
	shared: boolean?,
}
--- What arena.carry takes.
export type CarryFields = {
	--- The item. Up to 64 characters.
	id: string,
	--- Who.
	player: number,
}
--- What arena.drop takes.
export type DropFields = {
	--- The item. Up to 64 characters.
	id: string,
	--- Where it falls from. Default: where it is.
	at: Point?,
	--- How it is thrown, metres a second, 40 at most. Default: it falls.
	velocity: Point?,
}
--- What arena.removeItem takes.
export type RemoveItemFields = {
	--- Its id. One that is not there is no error. Up to 64 characters.
	id: string,
}
--- What arena.target takes.
export type TargetFields = {
	--- Your name for it. Up to 64 characters.
	id: string,
	--- Its middle.
	at: Point,
	--- A .obj or .glb of your map or mod. Up to 128 characters. Default: a practice target.
	model: string?,
	--- Metres across. 0.2 to 10. Default: 3.
	size: number?,
	--- Which way it faces, in degrees. Default: 0.
	yaw: number?,
	--- How far it moves to each side along x, in metres. 0 to 30. Default: 0.
	sway: number?,
	--- How fast it moves. 0 to 20. Default: 0.8.
	speed: number?,
	--- Seconds it is down after a hit. 0 to 60. Default: 1.6.
	rest: number?,
	--- Stands on a post. Default: true.
	post: boolean?,
	--- Other scripts may change it. Default: false.
	shared: boolean?,
}
--- What arena.removeTarget takes.
export type RemoveTargetFields = {
	--- Its id. One that is not there is no error. Up to 64 characters.
	id: string,
}
--- What arena.rock takes.
export type RockFields = {
	--- Your name for it. Up to 64 characters.
	id: string,
	--- Where.
	at: Point,
	--- Metres. 0.3 to 4, or an error.
	radius: number,
	--- Metres a second, 40 at most. Default: still.
	velocity: Point?,
	--- Other scripts may change it. Default: false.
	shared: boolean?,
}
--- What arena.removeRock takes.
export type RemoveRockFields = {
	--- Its id. One that is not there is no error. Up to 64 characters.
	id: string,
}
--- What arena.cloth takes.
export type ClothFields = {
	--- Your name for it. Up to 64 characters.
	id: string,
	--- The middle of the sheet. With `player`, metres from their feet the way they face: x right, y up, z behind, 5 at most.
	at: Point,
	--- Who wears it. They do not see their own in first person.
	player: number?,
	--- Which way it faces, in degrees. Default: 0.
	yaw: number?,
	--- Metres. 0.2 to 12. Default: 1.
	width: number?,
	--- Metres. 0.2 to 12. Default: 1.
	height: number?,
	--- Where it is held. Default: top.
	hang: ("top" | "side" | "corners" | "spread")?,
	--- A .png, .jpg or .ktx2 stretched once over it. Up to 128 characters.
	texture: string?,
	--- An .obj to use as the cloth, at its own size. Up to 128 characters.
	model: string?,
	--- Each part 0 to 4. Default: white.
	colour: Colour?,
	--- Metres a second, 40 at most. Default: none.
	wind: Point?,
	--- Heavier hangs straighter. 0.05 to 2. Default: 0.2.
	weight: number?,
	--- 0 is silk, 1 is a board. 0 to 1. Default: 0.
	stiffness: number?,
	--- Other scripts may change it. Default: false.
	shared: boolean?,
}
--- What arena.removeCloth takes.
export type RemoveClothFields = {
	--- Its id. One that is not there is no error. Up to 64 characters.
	id: string,
}
--- What arena.attach takes.
export type AttachFields = {
	--- Your name for it. Up to 64 characters.
	id: string,
	--- Who wears it, bots too.
	player: number,
	--- Where. The model's origin goes there, on every fighter.
	to: "head" | "chest" | "back" | "hips" | "leftShoulder" | "rightShoulder" | "leftHand" | "rightHand",
	--- A .glb or .obj of your map or mod, made facing -Z. Up to 128 characters.
	model: string,
	--- Metres from it, by the body: x right, y up, z behind. 1 at most. Default: on the place.
	at: Point?,
	--- Degrees: pitch, yaw, roll. Default: none.
	turn: Point?,
	--- Times its own size. 0.01 to 20. Default: 1.
	scale: number?,
	--- Multiplies the model's own, each part 0 to 4. Default: white.
	colour: Colour?,
	--- Other scripts may change it. Default: false.
	shared: boolean?,
}
--- What arena.detach takes.
export type DetachFields = {
	--- Its id. One that is not there is no error. Up to 64 characters.
	id: string,
}
--- What arena.moveObject takes.
export type MoveObjectFields = {
	--- What it is.
	kind: "zone" | "item" | "target" | "rock" | "cloth",
	--- Its id. Up to 64 characters.
	id: string,
	--- Where its middle goes.
	at: Point,
	--- For a rock or an item: metres a second, 40 at most. Default: still.
	velocity: Point?,
}
--- What arena.setEnabled takes.
export type SetEnabledFields = {
	--- What it is.
	kind: "zone" | "item" | "target" | "rock" | "cloth" | "attached" | "pickup",
	--- Its id. Up to 64 characters.
	id: string,
	--- On or off. Drop a carried item before switching it off.
	enabled: boolean,
}
--- What arena.mover takes.
export type MoverFields = {
	--- Its name.
	name: string,
	--- "open" works on a locked one too. "lock" stops people and triggers from opening it. "reset" also mends a broken model.
	action: "open" | "close" | "lock" | "unlock" | "place" | "hide" | "reset",
	--- For "place": where its pivot goes.
	at: Point?,
	--- For "place": degrees from how it was made. Default: 0.
	yaw: number?,
}
--- What arena.switch takes.
export type SwitchFields = {
	--- Their name.
	name: string,
	--- On, off, or the other way round.
	on: boolean | "toggle",
}
--- What arena.lamp takes.
export type LampFields = {
	--- Their name.
	name: string,
	--- Each part 0 to 1.
	colour: Colour?,
	--- How bright. 0 to 25.
	intensity: number?,
	--- How it burns.
	pattern: ("steady" | "flicker" | "pulse" | "strobe" | "candle")?,
}
--- What arena.trigger takes.
export type TriggerFields = {
	--- Their name.
	name: string,
	--- As if this player had.
	player: number?,
}
--- What arena.gate takes.
export type GateFields = {
	--- Its number, from 1, in the order the map has them. A two-way teleporter counts as two.
	gate: number,
	--- Open or shut.
	open: boolean,
}
--- What arena.spawnVehicle takes.
export type SpawnVehicleFields = {
	--- Where. Nothing checks that there is room.
	at: Point,
	--- Which way it faces, in degrees. Default: 0.
	yaw: number?,
	--- The Kestrel, which files call "buggy". Default: buggy.
	kind: "buggy"?,
}
--- What arena.board takes.
export type BoardFields = {
	--- Who.
	player: number,
	--- 0 the driver, 1 and 4 the right and left steps, 2 and 3 the right and left of the rear. Default: 0.
	seat: number?,
	--- Which, from 0, in the order they joined the match. Default: the nearest with that seat free.
	vehicle: number?,
}
--- What arena.vehicles takes.
export type VehiclesFields = {
	--- Whether drivers may fire from the wheel. They may not unless a script says so.
	driverShoots: boolean?,
}
--- What arena.addBot takes.
export type AddBotFields = {
	--- What it is called. Up to 24 characters. Default: Bot and its number.
	name: string?,
	--- Its side, from 0. Default: the game chooses.
	team: number?,
	--- How good it is, whatever the match is set to. Needs a game newer than build 156. Default: the match's.
	level: ("easy" | "medium" | "hard" | "dynamic")?,
	--- "steady", "marksman", "guardian", "hunter", "trickster" or "brawler", or one a mod adds. Needs a game newer than build 156. Default: the game chooses.
	personality: string?,
}
--- What arena.removeBot takes.
export type RemoveBotFields = {
	--- The bot. A person is an error.
	player: number,
}
--- What arena.botGoal takes.
export type BotGoalFields = {
	--- One bot.
	player: number?,
	--- The bots of one side. Default: every bot.
	team: number?,
	--- Zones of yours or shelters' rooms. Each bot goes to the nearest and stays in it. The first 8 count.
	volumes: {string}?,
	--- A place.
	at: Point?,
	--- A player to go after.
	chase: number?,
	--- An item of yours.
	item: string?,
	--- From 0.5 it matters more than what they are about; from 0.9 they drop everything. 0 to 1. Default: 0.
	priority: number?,
	--- Seconds until the order ends. They set off in time to make it. 0 to 600. Default: no end.
	deadline: number?,
	--- Takes the order back. Default: false.
	clear: boolean?,
}
--- What arena.botControl takes.
export type BotControlFields = {
	--- One bot.
	player: number?,
	--- The bots of one side.
	team: number?,
	--- "listen" takes nothing over and only calls `botThink`.
	parts: {"goal" | "target" | "aim" | "fire" | "move" | "gun" | "listen" | "all"},
	--- `false` gives them back. Default: true.
	on: boolean?,
}
--- What arena.botDo takes.
export type BotDoFields = {
	--- The bot.
	player: number,
	--- Where to go. Needs "goal".
	goal: Point?,
	--- What to look at. Needs "aim".
	look: Point?,
	--- Who to fight, 0 for nobody. Needs "target".
	target: number?,
	--- The gun to hold. Needs "gun".
	gun: string?,
	--- Needs "fire".
	fire: boolean?,
	--- One air blast. Needs "fire".
	blast: boolean?,
	--- Needs "move", as do the next three. -1 to 1.
	forward: number?,
	--- Less than 0 is left. -1 to 1.
	right: number?,
	--- Stays down.
	crouch: boolean?,
	--- One jump.
	jump: boolean?,
}
--- What arena.botHint takes.
export type BotHintFields = {
	--- Your name for it. Up to 64 characters.
	id: string,
	--- Somewhere good to be, to look at, or to stay away from.
	kind: "spot" | "watch" | "avoid",
	--- Where.
	at: Point,
	--- Metres. 0.5 to 100. Default: 5.
	radius: number?,
	--- Only for one side's bots. Default: every bot.
	team: number?,
}
--- What arena.removeBotHint takes.
export type RemoveBotHintFields = {
	--- Its id. Up to 64 characters.
	id: string,
}
--- What arena.button takes.
export type ButtonFields = {
	--- How it is lit.
	light: "off" | "on" | "flash",
}
--- What arena.bunkers takes.
export type BunkersFields = {
	--- Their numbers, from 1. Left out or empty, none.
	open: {number},
}
--- What arena.doors takes.
export type DoorsFields = {
	--- `true` opens them. Then leave the rest out.
	open: boolean?,
	--- Seconds until they are sealed. 0 to 120. Default: 0.
	shut: number?,
	--- Who has the credit for people caught outside.
	by: number?,
	--- For each door of a shelter, in the order it has them: {how long before the end it is shut, how long it takes to close}, in seconds.
	motion: {{number}}?,
}

local arena = {}

--- Sets how much time is left. Only in SCRIPTED; other modes ignore it.
function arena.timer(fields: TimerFields)
	rivet.emit("arena.timer", fields)
end
--- Your script keeps each player's score from here on. Turns the frag and score limits off and puts your heading on the standings. In DEATHMATCH, TEAM DEATHMATCH and SCRIPTED; an error in other modes, with one life a round, in an infection, and for a second script.
function arena.scoring(fields: ScoringFields)
	rivet.emit("arena.scoring", fields)
end
--- Changes a score. With `team`, adds to that side's score, in SCRIPTED only. With `player`, changes that player's own score, which needs `arena.scoring` first and stays between 0 and 30000.
function arena.score(fields: ScoreFields)
	rivet.emit("arena.score", fields)
end
--- Ends a SCRIPTED match with a side as the winner. Other modes ignore it: use `arena.winner`.
function arena.win(fields: WinFields)
	rivet.emit("arena.win", fields)
end
--- Ends the match in any mode. Give `player` or `team`, one of them. In a team mode a player's whole side wins. Does nothing once there is a winner.
function arena.winner(fields: WinnerFields)
	rivet.emit("arena.winner", fields)
end
--- A new round: takes away boulders, forgets who is in which zone and respawns everyone playing. Scores, zones, items, targets and teleporters stay as they are, and `start` is not called again.
function arena.reset()
	rivet.emit("arena.reset", {})
end
--- A ring that hurts whoever is outside it. A radius of 0 takes it away.
function arena.ring(fields: RingFields)
	rivet.emit("arena.ring", fields)
end
--- Moves a player to another side where they stand. They drop a flag they carry.
function arena.setTeam(fields: SetTeamFields)
	rivet.emit("arena.setTeam", fields)
end
--- Changes how fast, heavy and tough players are. Name a player or a side; with neither, everybody in the match. For a side it also holds for whoever joins it later.
function arena.stats(fields: StatsFields)
	rivet.emit("arena.stats", fields)
end
--- Holds a player out of the match, or lets them back in.
function arena.respawn(fields: RespawnFields)
	rivet.emit("arena.respawn", fields)
end
--- Freezes a player where they stand, or frees them.
function arena.freeze(fields: FreezeFields)
	rivet.emit("arena.freeze", fields)
end
--- Gives a player a glow everyone can see, for a leader, a target or a bounty.
function arena.mark(fields: MarkFields)
	rivet.emit("arena.mark", fields)
end
--- Puts a living player somewhere and stops them, with no effect shown.
function arena.place(fields: PlaceFields)
	rivet.emit("arena.place", fields)
end
--- Teleports a living player, with the effect at both ends. Kills an enemy standing there. An error for somebody in a vehicle.
function arena.teleport(fields: TeleportFields)
	rivet.emit("arena.teleport", fields)
end
--- Throws a player. Does nothing to somebody in a vehicle.
function arena.push(fields: PushFields)
	rivet.emit("arena.push", fields)
end
--- Takes health as any hit does: shields, mutators and the `damage` callback have their say.
function arena.hurt(fields: HurtFields)
	rivet.emit("arena.hurt", fields)
end
--- Gives health, armour or both. Whoever already has more than `cap` keeps it.
function arena.heal(fields: HealFields)
	rivet.emit("arena.heal", fields)
end
--- Kills a player whatever shield they have.
function arena.kill(fields: KillFields)
	rivet.emit("arena.kill", fields)
end
--- An explosion that hurts and throws everyone it can see: most in the middle, nothing at `radius`.
function arena.blast(fields: BlastFields)
	rivet.emit("arena.blast", fields)
end
--- Only inside `damage`: changes how much the hit takes. Ignored anywhere else.
function arena.damage(fields: DamageFields)
	rivet.emit("arena.damage", fields)
end
--- Only inside `death`: chooses how the death looks. Ignored anywhere else.
function arena.death(fields: DeathFields)
	rivet.emit("arena.death", fields)
end
--- Says which guns players may have and which they spawn with. Name a player or a side; with neither, everybody in the match. For a side it also holds for whoever joins it later.
function arena.loadout(fields: LoadoutFields)
	rivet.emit("arena.loadout", fields)
end
--- Adds guns to those a player has.
function arena.give(fields: GiveFields)
	rivet.emit("arena.give", fields)
end
--- Gives a living player a power-up. Your own gift does not call `powerup`.
function arena.powerup(fields: PowerupFields)
	rivet.emit("arena.powerup", fields)
end
--- Puts a gun on the map to pick up. 32 on a map at most, its own included. An error in modes with no gun pickups.
function arena.spawnWeapon(fields: SpawnWeaponFields)
	rivet.emit("arena.spawnWeapon", fields)
end
--- A banner in the middle of the screen. For everyone, or give `player` or `team`, not both. Empty text clears it.
function arena.message(fields: MessageFields)
	rivet.emit("arena.message", fields)
end
--- Text at the lower left that stays until you change it. For everyone, or give `player` or `team`, not both. Empty text clears it.
function arena.readout(fields: ReadoutFields)
	rivet.emit("arena.readout", fields)
end
--- One line under the score, for everyone. No text clears it.
function arena.status(fields: StatusFields)
	rivet.emit("arena.status", fields)
end
--- A large warning for everyone, with advice under it. No title clears it.
function arena.alert(fields: AlertFields)
	rivet.emit("arena.alert", fields)
end
--- A line in the feed.
function arena.say(fields: SayFields)
	rivet.emit("arena.say", fields)
end
--- Words that float at a place in the world. 64 at once; more are ignored. Using an id again changes that one.
function arena.label(fields: LabelFields)
	rivet.emit("arena.label", fields)
end
--- Takes a label away.
function arena.removeLabel(fields: RemoveLabelFields)
	rivet.emit("arena.removeLabel", fields)
end
--- Plays a sound once for everyone.
function arena.sound(fields: SoundFields)
	rivet.emit("arena.sound", fields)
end
--- Shows an effect once. It hurts nobody: use `arena.blast` for that.
function arena.effect(fields: EffectFields)
	rivet.emit("arena.effect", fields)
end
--- Puts a moment of yours forward for Play of the Game.
function arena.highlight(fields: HighlightFields)
	rivet.emit("arena.highlight", fields)
end
--- Tells the Play of the Game camera what to look at. Nobody's view changes during the match.
function arena.shot(fields: ShotFields)
	rivet.emit("arena.shot", fields)
end
--- A box that calls `zone` when a living player comes in and `zoneExit` when they leave. Nobody sees it. 32 at most. Give `min` and `max`, or `volume`.
function arena.zone(fields: ZoneFields)
	rivet.emit("arena.zone", fields)
end
--- Takes a zone away. `zoneExit` is not called.
function arena.removeZone(fields: RemoveZoneFields)
	rivet.emit("arena.removeZone", fields)
end
--- A thing to pick up and carry. 16 at most. `pickup`, `drop` and `itemLost` tell you what becomes of it.
function arena.item(fields: ItemFields)
	rivet.emit("arena.item", fields)
end
--- Has a player carry an item. They drop it when they die. `pickup` is not called.
function arena.carry(fields: CarryFields)
	rivet.emit("arena.carry", fields)
end
--- Takes an item from whoever carries it. They cannot pick it up again for a second.
function arena.drop(fields: DropFields)
	rivet.emit("arena.drop", fields)
end
--- Takes an item away. Nothing is called.
function arena.removeItem(fields: RemoveItemFields)
	rivet.emit("arena.removeItem", fields)
end
--- Something to shoot. `targetHit` tells you who hit it. 64 at most.
function arena.target(fields: TargetFields)
	rivet.emit("arena.target", fields)
end
--- Takes a target away.
function arena.removeTarget(fields: RemoveTargetFields)
	rivet.emit("arena.removeTarget", fields)
end
--- A boulder that rolls and kills whoever it runs over. 32 at most. It is gone after two minutes or below the map, which calls `rockGone`.
function arena.rock(fields: RockFields)
	rivet.emit("arena.rock", fields)
end
--- Takes a boulder away. `rockGone` is not called.
function arena.removeRock(fields: RemoveRockFields)
	rivet.emit("arena.removeRock", fields)
end
--- A banner, a curtain, or a cape a player wears. 32 at most. For the eye only: it stops no shot and no player. To change one, hang it again under its id.
function arena.cloth(fields: ClothFields)
	rivet.emit("arena.cloth", fields)
end
--- Takes a cloth down.
function arena.removeCloth(fields: RemoveClothFields)
	rivet.emit("arena.removeCloth", fields)
end
--- Puts a model on a player's body: a hat, a crown, a backpack. 8 on one player and 128 in all. For the eye only: it cannot be hit. Gone when they leave. Needs a game newer than build 156.
function arena.attach(fields: AttachFields)
	rivet.emit("arena.attach", fields)
end
--- Takes a model off a player. Needs a game newer than build 156.
function arena.detach(fields: DetachFields)
	rivet.emit("arena.detach", fields)
end
--- Moves something you made without making it anew. A carried item, a worn cloth and an attached model cannot be moved.
function arena.moveObject(fields: MoveObjectFields)
	rivet.emit("arena.moveObject", fields)
end
--- Switches something you made off and on again without losing it. Off, nobody sees it or touches it. With kind "pickup" it starts or stops the map's pickups that have this trigger id.
function arena.setEnabled(fields: SetEnabledFields)
	rivet.emit("arena.setEnabled", fields)
end
--- Works a Mover. Doors and lifts take "open", "close", "lock" and "unlock"; a mover whose motion is "model" takes "place", "hide" and "reset".
function arena.mover(fields: MoverFields)
	rivet.emit("arena.mover", fields)
end
--- Turns lamps, sounds, effects, pushes, hazards, teleporters, ground and triggers on or off. Switched on again, a sound that does not loop is heard again. It arms a trigger that works once.
function arena.switch(fields: SwitchFields)
	rivet.emit("arena.switch", fields)
end
--- Changes how lamps look, whether they are on or not. What you leave out stays.
function arena.lamp(fields: LampFields)
	rivet.emit("arena.lamp", fields)
end
--- Sets the map's Triggers off. Does nothing while one is off or resting.
function arena.trigger(fields: TriggerFields)
	rivet.emit("arena.trigger", fields)
end
--- Opens or closes one way through a teleporter. To work teleporters by name, use `arena.switch`.
function arena.gate(fields: GateFields)
	rivet.emit("arena.gate", fields)
end
--- Puts a vehicle on the map. 255 at most.
function arena.spawnVehicle(fields: SpawnVehicleFields)
	rivet.emit("arena.spawnVehicle", fields)
end
--- Puts a living player or bot in a vehicle. An error if the seat is taken or the other side has the vehicle.
function arena.board(fields: BoardFields)
	rivet.emit("arena.board", fields)
end
--- Rules for every vehicle this match.
function arena.vehicles(fields: VehiclesFields)
	rivet.emit("arena.vehicles", fields)
end
--- Adds a bot. An error when the match is full.
function arena.addBot(fields: AddBotFields)
	rivet.emit("arena.addBot", fields)
end
--- Takes a bot out of the match.
function arena.removeBot(fields: RemoveBotFields)
	rivet.emit("arena.removeBot", fields)
end
--- Tells bots where to go. They still fight and find their own way. Give one of `volumes`, `at`, `chase` and `item`. An order for one bot comes before one for its side, and that before one for all.
function arena.botGoal(fields: BotGoalFields)
	rivet.emit("arena.botGoal", fields)
end
--- Takes over parts of bots, or gives them back. Name a bot or a side; with neither, every bot. `botThink` then tells you ten times a second what each one sees, and `arena.botDo` moves it.
function arena.botControl(fields: BotControlFields)
	rivet.emit("arena.botControl", fields)
end
--- Says what a bot does with the parts you control. It goes on doing it until you say otherwise; `jump` and `blast` are done once.
function arena.botDo(fields: BotDoFields)
	rivet.emit("arena.botDo", fields)
end
--- Tells bots about a place. 64 at most; more are ignored.
function arena.botHint(fields: BotHintFields)
	rivet.emit("arena.botHint", fields)
end
--- Takes a hint back.
function arena.removeBotHint(fields: RemoveBotHintFields)
	rivet.emit("arena.removeBotHint", fields)
end
--- Sets the lamp of the map's button. Standing on it calls `press` whatever the lamp shows.
function arena.button(fields: ButtonFields)
	rivet.emit("arena.button", fields)
end
--- Says which shelters take people in.
function arena.bunkers(fields: BunkersFields)
	rivet.emit("arena.bunkers", fields)
end
--- Opens the shelters' doors, or closes them over a time. `sealed` is called when they are shut, unless `shut` is 0.
function arena.doors(fields: DoorsFields)
	rivet.emit("arena.doors", fields)
end

return arena
