# Hunting Packs

Bots that play as a team, for Team Deathmatch and Capture the Flag. It is optional: nothing of it is in the game itself, whose standard bots stay as they are. It is also the worked example of a mod that changes what bots do.

## What it does

- **Calls.** A bot that has an enemy in view calls it out after a moment to react. A side has one channel: one bot speaks at a time, a call takes 0.9 seconds, at most three wait and none longer than two seconds. Only when it has been said do living bots of that side know, to the nearest three metres, where the enemy *was*. It is forgotten six seconds after the sighting.
- **Nobody knows more than they saw.** The script reads only `botThink` (what each bot sees), never `tick`, where every player's real place is. The other side hears nothing. The dead neither speak nor listen, a call cut short by a death is lost, and a bot that comes back starts knowing nothing.
- **Jobs.** As a round starts each side shares out lead, left, right and cover. Up to three answer one call: the lead straight, the wings from either side, cover only when it is near. A call for help (under 40 health) goes first.
- **Capture the Flag.** The game's own flag jobs stay in charge. Only bots within 25 m answer a call, or 45 m for the one at home when its base is in danger. Whoever carries a flag is never given an order, and while either flag is out nobody is.
- **Falling back.** Orders are the ordinary `arena.botGoal`, last 1.5 seconds and are weighed by the bot. With nothing fresh to act on there is none, and the bot plays as the game has it. The map's bomb comes first.

`rules/packs/radio.luau` is all of that, without a game command in it. `rules/packs/rule.luau` connects it to the game.

## What it costs

Whoever runs the match checks ten times a second what every bot can see, which the game does not otherwise do for a script. With 12 bots on a Windows PC (31 December 2026, two runs of about 25 seconds in each mode with and without it), the average server tick was about 0.4 ms either way. The heavier ticks rose: one in twenty took 1.3 ms or more, against 0.6 ms without it, and the slowest with it was 2.6 ms. A tick has 8.3 ms. A match without the mod pays nothing.

## Modes it is not offered in

- **Nuclear Football.** The game already runs a side's calls there (keeper, one on the ball, support, cover). `botThink` tells a script neither where a bot has seen the ball nor which of those jobs it has, and an `arena.botGoal` does not count while the game places its players. Taking over their goals instead would switch the keeper off. It needs the ball as each bot perceives it, and its job, in `botThink`.
- **Onslaught and Invasion.** Orders outrank the game's choice of point, and a script is not told which point a bot was given.

## Trying it

`python tools/test.py packs` plays `tests/*.json` in the game. `luau mods/packs/tests/unit/radio.test.luau` runs the rules above by themselves, with the Luau command line tool.
