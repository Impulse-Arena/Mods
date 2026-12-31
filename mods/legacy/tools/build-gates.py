"""Midway V1's teleporters as the first version of the game drew them.

    python tools/build-gates.py            writes maps/midway/gates and puts them in map.rivetscene (again)

The first game had no model for them: ArenaGateMarks.cs and ArenaMap.cs drew each from numbers (Impulse Arena's first
commit, e937a64, 13 October 2026). This is the same column, rings, plate, pylons, rims and lamp, from the same numbers.
The game still runs them: `view: none` on a teleporter only leaves its look to the map (docs/PORTALS.md in the game).
"""
import json, math, uuid
from pathlib import Path

MAP = Path(__file__).resolve().parents[1] / 'maps/midway'
GATES = MAP / 'gates'
WIDE, TALL, EXIT_TALL = 0.8, 2.7, 1.2           # ArenaGateMarks: Wide, Tall and the way out's column
TONE = (0.3, 0.95, 1.0)                         # ArenaGateMarks.Tone
MATERIALS = {                                   # ArenaMap: the plate, Dark and Glow
    'gate-plate': {'colour': [0.06, 0.08, 0.1]}, 'gate-pylon': {'colour': [0.13, 0.15, 0.18]},
    'gate-glow': {'colour': [0.25, 0.95, 1], 'unshaded': True}}


def write(name, points, uvs, faces):
    # The game turns v over as it reads a model, so it is written turned over.
    lines = [f'# Midway V1 teleporter, original Impulse Arena work.', 'mtllib gate.mtl', f'o {name}',
             *('v {:.5g} {:.5g} {:.5g}'.format(*p) for p in points), *('vt {:.6g} {:.6g}'.format(u, 1 - v) for u, v in uvs), 'vn 0 1 0', 'usemtl Gate',
             *('f ' + ' '.join(f'{i + 1}/{i + 1}/1' for i in f) for f in faces)]
    (GATES / f'{name}.obj').write_text('\n'.join(lines) + '\n', newline='\n')


def column(name, height):
    """An open tube of 28 sides; its picture runs once round and once up."""
    points, uvs, faces = [], [], []
    for i in range(29):
        a = i * math.tau / 28
        for y in (0, 1):
            points.append((math.cos(a) * WIDE, y * height, math.sin(a) * WIDE)); uvs.append((i / 28, y))
        if i < 28: b = i * 2; faces += [(b, b + 1, b + 2), (b + 1, b + 3, b + 2)]
    write(name, points, uvs, faces)


def rings(name, count, radius, height):
    """Flat rings of 32 sides, 0.86 of their width inside. ring.wgsl moves them: uv is (which one of how many, how far out)."""
    points, uvs, faces = [], [], []
    for n in range(count):
        first = len(points)
        for i in range(32):
            a = i * math.tau / 32
            for k in (1, 0.86):
                points.append((math.cos(a) * k * radius, height * n / max(count - 1, 1), math.sin(a) * k * radius)); uvs.append(((n + 0.5) / count, k))
            b, c = first + i * 2, first + (i + 1) % 32 * 2
            faces += [(b, b + 1, c), (b + 1, c + 1, c)]
    write(name, points, uvs, faces)


def entity(name, at, kind, properties):
    return {'id': str(uuid.uuid5(uuid.NAMESPACE_URL, f'impulse-arena/legacy/midway/{name}')), 'name': name,
            'localTransform': {'position': dict(zip('xyz', (round(v, 4) for v in at))), 'rotationEulerDegrees': {'x': 0, 'y': 0, 'z': 0}, 'scale': {'x': 1, 'y': 1, 'z': 1}},
            'components': [{'type': f'ImpulseArena.{kind}', 'properties': properties}]}


def look(name, entry, exit):
    """One teleporter's things (ArenaMap: 'The way in: a dark plate with a bright rim and four short pylons')."""
    add = lambda at, *v: tuple(a + b for a, b in zip(at, v))
    size = lambda *half: dict(zip('xyz', (round(h * 2, 4) for h in half)))
    colour = lambda *c: dict(zip('xyz', c))
    block = lambda what, at, half, material: entity(f'{name} {what}', at, 'Block', {'size': size(*half), 'material': material, 'solid': False, 'drawn': True})
    prop = lambda what, at, model: entity(f'{name} {what}', at, 'Prop', {'model': f'gates/{model}.obj', 'solid': False, 'half': {'x': 1, 'y': 1, 'z': 1}})
    out = [block('plate', add(entry, 0, .03, 0), (1, .05, 1), 'gate-plate'),
           entity(f'{name} rim', add(entry, 0, .06, 0), 'Outline', {'size': size(1, 0, 1), 'colour': colour(.25, .95, 1), 'inner': True})]
    for i, (x, z) in enumerate((x, z) for x in (-.92, .92) for z in (-.92, .92)):
        out += [block(f'pylon {i + 1}', add(entry, x, .3, z), (.1, .3, .1), 'gate-pylon'), block(f'pylon light {i + 1}', add(entry, x, .63, z), (.1, .04, .1), 'gate-glow')]
    return out + [
        entity(f'{name} lamp', add(entry, 0, 1.4, 0), 'Lamp', {'intensity': 2.5, 'range': 7, 'colour': colour(.25, .95, 1)}),
        prop('column', add(entry, 0, .08, 0), 'entry-column'), prop('rings', entry, 'entry-rings'),
        entity(f'{name} exit rim', exit, 'Outline', {'size': size(.8, 0, .8), 'colour': colour(.1, .45, .5), 'inner': True}),
        prop('exit column', add(exit, 0, .05, 0), 'exit-column'), prop('exit rings', exit, 'exit-rings')]


def main():
    GATES.mkdir(exist_ok=True)
    column('entry-column', TALL); column('exit-column', EXIT_TALL)
    rings('entry-rings', 3, WIDE * 1.05, TALL); rings('exit-rings', 2, 1.25, 0.08)
    (GATES / 'gate.mtl').write_text('newmtl Gate\nKd 1 1 1\nmap_Kd white.png\n', newline='\n')
    from PIL import Image
    Image.new('RGB', (4, 4), 'white').save(GATES / 'white.png')
    path = MAP / 'map.rivetscene'
    raw = path.read_bytes(); scene = json.loads(raw.decode('utf-8-sig'))
    ours = {e['id'] for e in scene['entities'] if e['name'].startswith('Gate look ')}
    scene['entities'] = [e for e in scene['entities'] if e['id'] not in ours]
    place = {e['id']: e for e in scene['entities']}
    spot = lambda e: tuple(e['localTransform']['position'][k] for k in 'xyz')
    added = []
    for e in list(scene['entities']):
        for c in e['components']:
            if c['type'] in ('ImpulseArena.Teleporter', 'ImpulseArena.TeleportExit'): c['properties']['view'] = 'none'
            if c['type'] == 'ImpulseArena.Teleporter': added += look(f"Gate look {e['name'].split()[-1]}", spot(e), spot(place[c['references']['Exit']]))
            if c['type'] == 'ImpulseArena.Map':
                p = c['properties']
                p['materials'].update(MATERIALS)
                p['fighter'] = {'soldier': 'characters/ArenaSoldier', 'pieces': 'characters/Gore'}
                p['modelFinishes'] = {f'gates/{end}-{part}.obj': {'shader': f'gates/{part.rstrip("s") if part == "rings" else part}.wgsl', 'blend': 'additive',
                    'parameters': {'colors': {'glow': {'x': TONE[0], 'y': TONE[1], 'z': TONE[2], 'a': strength}}}}
                    for end, part, strength in (('entry', 'column', 1), ('entry', 'rings', 1), ('exit', 'column', .45), ('exit', 'rings', 0))}
    scene['entities'] += added
    text = json.dumps(scene, indent=1, ensure_ascii=False)
    path.write_bytes((text.replace('\n', '\r\n') if b'\r\n' in raw else text).encode('utf-8') + (b'\n' if raw.endswith(b'\n') else b''))
    print(f'{len(added)} things at {len(added) // 16 if added else 0} teleporters')


if __name__ == '__main__': main()
