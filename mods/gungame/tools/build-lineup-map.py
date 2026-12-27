# Writes the Gun Game mod's own map, THE LINEUP (docs/MODS.md): the Shooting Range's deck made into a Gun Game arena.
# The deck is the range's (40 m wide, walled, ruled every five metres, the orange firing line); along the firing line
# stands the lineup, a glowing plinth for each rung of the ladder, and down the lanes cover where the targets stood.
#
#   python mods/gungame/tools/build-lineup-map.py    writes mods/gungame/maps/lineup/map.rivetscene
#   python tools/build.py gungame                    cooks it with the rest of the mod
#
# The map is offered only with the Gun Game modifier (mod.json, "onlyWith").
import json, uuid
from pathlib import Path

here = Path(__file__).resolve().parents[1]
out = here / 'maps' / 'lineup'
NS = uuid.UUID('9b1d7c55-1f0e-4f43-a8a2-5d0f3f6e2b10')
entities, counts = [], {}

def ent(name, pos, comp, props, refs=None):
    counts[name] = counts.get(name, 0) + 1
    full = f'{name} {counts[name]}'
    e = {'id': str(uuid.uuid5(NS, full)), 'name': full,
         'localTransform': {'position': dict(zip('xyz', map(float, pos))), 'rotationEulerDegrees': {'x': 0, 'y': 0, 'z': 0}, 'scale': {'x': 1, 'y': 1, 'z': 1}},
         'components': [{'type': 'ImpulseArena.' + comp, 'properties': props} | ({'references': refs} if refs else {})]}
    entities.append(e); return e['id']

def block(name, x0, x1, y0, y1, z0, z1, material, solid=True, rim=False):
    ent(name, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), 'Block',
        {'size': {'x': x1 - x0, 'y': y1 - y0, 'z': z1 - z0}, 'material': material, 'solid': solid, 'drawn': True, 'rim': rim})

X, NEAR, FAR = 20, 22, -64
block('Deck', -X, X, -3, 0, FAR - 2, NEAR, 'floor')
for z in range(5, FAR, -5): block('Lane rule', -X, X, 0, .02, z - .03, z + .03, 'rule', solid=False)
block('Firing line', -X, X, 0, .025, 10 - .08, 10 + .08, 'line', solid=False)
block('Back wall', -X, X, 0, 8, FAR - 2, FAR, 'wall')
block('Rear wall', -X, X, 0, 5, NEAR, NEAR + 1, 'wall')
for s in (-1, 1): block('Side wall', min(s * X, s * (X + 1)), max(s * X, s * (X + 1)), 0, 5, FAR - 2, NEAR + 1, 'wall')

# The lineup: fifteen plinths across the firing line, cool to hot, the ladder's order left to right.
for i in range(15):
    x = (i - 7) * 2.4; heat = i / 14
    block('Lineup plinth', x - .35, x + .35, 0, .6, 13.6, 14.4, 'plinth', rim=True)
    block('Lineup plate', x - .32, x + .32, .6, .64, 13.65, 14.35, 'hot' if heat > .66 else 'warm' if heat > .33 else 'cool', solid=False)

# Cover down the lanes where the target rows stood (10, 20, 35 and 55 m out), a low wall to jump and a tall one to hide.
for dist, xs in ((10, (-12, 0, 12)), (20, (-6, 6)), (35, (-14, 0, 14)), (55, (-8, 8))):
    z = 10 - dist
    for x in xs:
        tall = (x + dist) % 2 == 0
        block('Cover', x - 2.5, x + 2.5, 0, 2.6 if tall else 1.1, z - .6, z + .6, 'crate')
# A raised gallery at the far end, reached by a ramp of steps each side.
block('Gallery', -X, X, 0, 3, FAR, FAR + 6, 'plinth', rim=True)
for s in (-1, 1):
    for k in range(5):
        block('Gallery step', s * 16 - 2, s * 16 + 2, 0, .6 * (k + 1), FAR + 6 + (4 - k) * 1.2, FAR + 6 + (5 - k) * 1.2, 'plinth')

spawns = [(-15, 18), (15, 18), (0, 19), (-17, -2), (17, -2), (0, -18), (-15, -40), (15, -40), (0, -59), (-10, -30)]
for x, z in spawns: ent('Spawn', (x, .05, z), 'Spawn', {'team': None})
for x, z in ((-18, 8), (18, 8), (0, -28), (-18, -48), (18, -48), (0, -59)): ent('Pickup', (x, .9, z), 'Pickup', {'appearance': 'medium', 'amount': 50, 'cap': 150, 'respawn': 25, 'size': 1})
for x, z in ((-10, 6), (10, 6), (-10, -20), (10, -20), (-10, -46), (10, -46)):
    ent('Lamp', (x, 7, z), 'Lamp', {'intensity': 3.5, 'range': 22, 'colour': {'x': .85, 'y': .95, 'z': 1}})
for x in range(-16, 17, 8):
    for z in range(16, FAR + 6, -8): ent('Bot place', (x, 0, z), 'BotPlace', {})
for p in ((-14, 10, 18), (14, 10, -50), (0, 12, -20)): ent('Death view', p, 'DeathView', {})

material = lambda colour, texture=None, metres=4, unshaded=False: {k: v for k, v in {'colour': colour, 'texture': texture, 'metres': metres, 'unshaded': unshaded or None}.items() if v is not None}
settings = {
    'title': 'The Lineup', 'author': 'Impulse Arena', 'players': '2-10',
    'description': 'The Shooting Range made into a Gun Game arena: the whole ladder on plinths along the firing line, cover where the targets stood, a gallery at the far end.',
    'music': {'source': 'global'},
    'modifiers': {'default': ['gungame', 'spawnshield'], 'locked': ['gungame']},
    'light': {'ambient': [.78, .8, .84], 'ambientLevel': .55, 'sun': [1, .96, .9], 'sunLevel': 1.2, 'sunAngles': [-60, -30, 0]},
    'materials': {
        'floor': material([.2, .26, .32], 'textures/Concrete046.png', 4), 'wall': material([.62, .62, .6], 'textures/Concrete034.png', 3.5),
        'plinth': material([.16, .18, .22], 'textures/MetalPlates008.png', 2), 'crate': material([.5, .5, .52], 'textures/DiamondPlate008C.png', 2),
        'rule': material([.1, .45, .5], unshaded=True), 'line': material([.95, .35, .15], unshaded=True),
        'cool': material([.2, .75, 1.1], unshaded=True), 'warm': material([.75, .6, .55], unshaded=True), 'hot': material([1.1, .3, .2], unshaded=True)},
}
head = {'id': str(uuid.uuid5(NS, 'Map')), 'name': 'Map', 'components': [{'type': 'ImpulseArena.Map', 'properties': settings}]}
extra = [{'id': str(uuid.uuid5(NS, 'extent')), 'name': 'extent 0', 'components': [{'type': 'ImpulseArena.Map.Extent', 'properties': {'order': 0, 'items': [X, 45]}}]},
         {'id': str(uuid.uuid5(NS, 'orbit')), 'name': 'orbit 0', 'components': [{'type': 'ImpulseArena.Map.Orbit', 'properties': {'order': 0, 'items': [0, 14, -21]}}]}]
out.mkdir(parents=True, exist_ok=True)
(out / 'map.rivetscene').write_text(json.dumps({'formatVersion': 2, 'name': 'The Lineup', 'entities': [head, *entities, *extra]}, indent=1) + '\n', encoding='utf-8')
print(out / 'map.rivetscene', len(entities), 'entities')
