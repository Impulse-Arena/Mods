-- What Impulse Arena gives every script, for an editor's Luau language server. Written by tools/creator-api.py in the game's repository. Changes made here are lost.
type ArenaCommand = "arena.timer" | "arena.scoring" | "arena.score" | "arena.win" | "arena.winner" | "arena.reset" | "arena.ring" | "arena.setTeam" | "arena.stats" | "arena.respawn" | "arena.freeze" | "arena.mark" | "arena.place" | "arena.teleport" | "arena.push" | "arena.hurt" | "arena.heal" | "arena.kill" | "arena.blast" | "arena.damage" | "arena.death" | "arena.loadout" | "arena.give" | "arena.powerup" | "arena.spawnWeapon" | "arena.message" | "arena.readout" | "arena.status" | "arena.alert" | "arena.say" | "arena.label" | "arena.removeLabel" | "arena.sound" | "arena.effect" | "arena.highlight" | "arena.shot" | "arena.zone" | "arena.removeZone" | "arena.item" | "arena.carry" | "arena.drop" | "arena.removeItem" | "arena.target" | "arena.removeTarget" | "arena.rock" | "arena.removeRock" | "arena.cloth" | "arena.removeCloth" | "arena.attach" | "arena.detach" | "arena.moveObject" | "arena.setEnabled" | "arena.mover" | "arena.switch" | "arena.lamp" | "arena.trigger" | "arena.gate" | "arena.spawnVehicle" | "arena.board" | "arena.vehicles" | "arena.addBot" | "arena.removeBot" | "arena.botGoal" | "arena.botControl" | "arena.botDo" | "arena.botHint" | "arena.removeBotHint" | "arena.button" | "arena.bunkers" | "arena.doors"

declare rivet: {
	--- Asks the game for a command, which has to be in the script's `uses`. The arena module does this for you, with help on every field.
	emit: (command: ArenaCommand, fields: any) -> (),
	--- What a callback's field holds when there is nothing to tell. It is not nil: compare with it.
	null: any,
	--- An empty list, where a command has to be told it is one.
	array: () -> {any},
}

declare task: {
	--- Waits inside a callback while the match goes on. A new match cancels it.
	wait: (seconds: number?) -> (),
	--- Calls a function later, with what follows it. Gives an id for task.cancel.
	delay: (seconds: number, callback: (...any) -> (), ...any) -> number,
	--- Cancels a delay. False if it has already run.
	cancel: (id: number) -> boolean,
}
