# Writes the Gun Game mod's Shooting Range (docs/MODS.md): an offline practice map, played through the mod's practice
# mode (mod.json "practice"). Everything that is the range's alone is in the map's folder and so in its package:
#
#   map.rivetscene   the deck, walls, lane rules and firing line, a stand under every gun and the gun on it (written here)
#   layout.luau      where the targets stand and the words over the lanes and guns (written here)
#   range.luau       the range's rules (by hand): it places the targets (arena.target) and labels (arena.label) from
#                    layout.luau and keeps the hits, damage, DPS, accuracy and streaks (arena.readout, arena.message)
#   target-large.obj, target-small.obj, targets.mtl, targets.png
#                    the targets (by hand): Kenney's Blaster Kit, CC0 (NOTICE.md beside them)
#
# The guns are the game's and the mods' in the game's order (weakest first), so run this again when guns are added:
#
#   python mods/gungame/tools/build-range-map.py    writes mods/gungame/maps/range/ (reads the game's guns from
#                                                   ../ImpluseArena, or IMPULSE_ARENA)
#   python tools/build.py gungame                   cooks it with the rest of the mod
#
# After that the map is the Arena Editor's to change like any other: open mods/gungame/maps/range in
# ImpulseArenaEditor.exe, or community/mods/... in a build. This script writes it over, so keep hand changes there
# or here, not both.
import json, os, re, shutil, uuid
from pathlib import Path

here = Path(__file__).resolve().parents[1]
game = Path(os.environ.get('IMPULSE_ARENA') or here.parents[2] / 'ImpluseArena')
out = here / 'maps' / 'range'
NS = uuid.UUID('5d0b9e3a-7c41-4a2f-9f6e-2b8c1d4e7a93')
entities, counts = [], {}

def ent(name, pos, comp, props, yaw=0):
    counts[name] = counts.get(name, 0) + 1
    full = f'{name} {counts[name]}'
    entities.append({'id': str(uuid.uuid5(NS, full)), 'name': full,
        'localTransform': {'position': dict(zip('xyz', map(float, pos))), 'rotationEulerDegrees': {'x': 0, 'y': float(yaw), 'z': 0}, 'scale': {'x': 1, 'y': 1, 'z': 1}},
        'components': [{'type': 'ImpulseArena.' + comp, 'properties': props}]})

def block(name, x0, x1, y0, y1, z0, z1, material, solid=True, rim=False):
    ent(name, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), 'Block',
        {'size': {'x': x1 - x0, 'y': y1 - y0, 'z': z1 - z0}, 'material': material, 'solid': solid, 'drawn': True, 'rim': rim})

def table(path):
    text = re.sub(r'^\s*//.*$', '', path.read_text(encoding='utf-8'), flags=re.M)
    return json.loads(text)['weapons']

# The guns in the game's order: its own in their places (power 0, 1, 2...), the mod's where their power puts them.
own = table(game / 'assets' / 'weapons.json'); mods = table(here / 'weapons.json')
guns = [(w.get('power', i), i, w) for i, w in enumerate(own)] + [(w.get('power', 1000 + j), len(own) + j, w) for j, w in enumerate(mods)]
guns = [w for _, _, w in sorted(guns, key=lambda g: (g[0], g[1]))]

X, LINE, FAR = 20, 10, -62
# The deck, ruled every five metres from the firing line, walled on three sides and behind the shooter.
block('Deck', -X, X, -3, 0, FAR - 2, LINE + 12, 'deck')
for z in range(LINE - 5, FAR, -5): block('Lane rule', -X, X, 0, .02, z - .03, z + .03, 'rule', solid=False)
block('Firing line', -X, X, 0, .024, LINE - .08, LINE + .08, 'line', solid=False)
block('Back wall', -X, X, 0, 8, FAR - 2, FAR, 'wall')
block('Rear wall', -X, X, 0, 4, LINE + 12, LINE + 13, 'wall')
for s in (-1, 1): block('Side wall', min(s * X, s * (X + 1)), max(s * X, s * (X + 1)), 0, 4, FAR - 2, LINE + 13, 'wall')

# A stand under each gun along the firing line, weakest on the left, its plate cool to hot along the rack; the gun on
# it is there again the moment it is taken.
n = len(guns); step = min(4, 36 / max(1, n - 1)); stands = []
for i, w in enumerate(guns):
    x = (i - (n - 1) / 2) * step; z = LINE + 4
    block('Stand footing', x - .42, x + .42, 0, .06, z - .42, z + .42, 'footing')
    block('Stand', x - .16, x + .16, .06, .66, z - .16, z + .16, 'stand')
    block('Stand plate', x - .36, x + .36, .62, .67, z - .36, z + .36, f'plate{i}', solid=False)
    ent('Weapon', (x, .9, z), 'WeaponSpawn', {'gun': w['id'], 'respawn': 0})
    stands.append((x, z, f"{i + 1}  {w.get('title', w['id'].upper())}"))

for x in (-2, 2): ent('Spawn', (x, .05, LINE + 9), 'Spawn', {'team': None}, yaw=0)
for x, z in ((-12, 0), (12, 0), (-12, -30), (12, -30), (0, -55), (0, 16)):
    ent('Lamp', (x, 7, z), 'Lamp', {'intensity': 3, 'range': 24, 'colour': {'x': .9, 'y': .95, 'z': 1}})

material = lambda colour, texture=None, metres=4, unshaded=False: {k: v for k, v in {'colour': colour, 'texture': texture, 'metres': metres, 'unshaded': unshaded or None}.items() if v is not None}
plates = {}
for i in range(n):
    heat = i / max(1, n - 1)
    plates[f'plate{i}'] = material([round(.2 + heat * .9, 3), round(.75 - heat * .45, 3), round(1.1 - heat * .9, 3)], unshaded=True)
settings = {
    'title': 'Shooting Range', 'author': 'Impulse Arena', 'players': '1',
    'description': 'Every gun on a stand along the firing line, targets down the lanes at 10, 20, 35 and 55 m. Offline practice from the Gun Game mod.',
    'music': {'source': 'global'}, 'introSeconds': 0,
    'light': {'ambient': [.78, .8, .84], 'ambientLevel': .55, 'sun': [1, .96, .9], 'sunLevel': 1.2, 'sunAngles': [-60, -30, 0]},
    'materials': {
        'deck': material([.2, .26, .32], 'textures/Concrete046.png', 4), 'wall': material([.62, .62, .6], 'textures/Concrete034.png', 3.5),
        'rule': material([.1, .45, .5], unshaded=True), 'line': material([.95, .35, .15], unshaded=True),
        'footing': material([.12, .13, .16]), 'stand': material([.16, .18, .22]), **plates},
    'weapons': {'allowed': [w['id'] for w in guns], 'start': ['rocket'], 'supply': False, 'recharge': 0},
    'script': {'file': 'range.luau', 'modules': {'layout': 'layout.luau'}, 'mode': False, 'uses': ['arena.target', 'arena.label', 'arena.readout', 'arena.message']},
}
head = {'id': str(uuid.uuid5(NS, 'Map')), 'name': 'Map', 'components': [{'type': 'ImpulseArena.Map', 'properties': settings}]}
extra = [{'id': str(uuid.uuid5(NS, 'extent')), 'name': 'extent 0', 'components': [{'type': 'ImpulseArena.Map.Extent', 'properties': {'order': 0, 'items': [X, 45]}}]},
         {'id': str(uuid.uuid5(NS, 'orbit')), 'name': 'orbit 0', 'components': [{'type': 'ImpulseArena.Map.Orbit', 'properties': {'order': 0, 'items': [0, 14, -21]}}]}]
out.mkdir(parents=True, exist_ok=True)
(out / 'map.rivetscene').write_text(json.dumps({'formatVersion': 2, 'name': 'Shooting Range', 'entities': [head, *entities, *extra]}, indent=1) + '\n', encoding='utf-8')

# The targets: rows at 10, 20, 35 and 55 m from the firing line, the far ones bigger; the second and last rows sway.
targets, labels = [], []
for distance, count, size, sway in ((10, 5, 3, 0), (20, 4, 3.5, 2.5), (35, 3, 4.5, 0), (55, 3, 6, 5)):
    z = LINE - distance
    for i in range(count):
        x = (i - (count - 1) / 2) * 30 / count
        targets.append(f'    {{ id = "t{distance}-{i + 1}", model = "{"target-small" if size < 4 else "target-large"}.obj", at = {{ {x:.3f}, {1.6 + size * .1:.3f}, {z} }}, size = {size}, sway = {sway} }},')
    labels.append(f'    {{ id = "lane{distance}", at = {{ -17, 1.2, {z} }}, text = "{distance} m" }},')
for i, (x, z, text) in enumerate(stands): labels.append(f'    {{ id = "gun{i + 1}", at = {{ {x:.3f}, 2.1, {z} }}, text = "{text}" }},')
layout = ["-- Written by tools/build-range-map.py: where the range's targets stand and the words over its lanes and guns.",
          'return {', f'  guns = {min(9, n)},', '  targets = {', *targets, '  },', '  labels = {', *labels, '  },', '}']
(out / 'layout.luau').write_text(chr(10).join(layout) + chr(10), encoding='utf-8')
print(out, len(entities), 'entities,', len(targets), 'targets,', n, 'guns')
