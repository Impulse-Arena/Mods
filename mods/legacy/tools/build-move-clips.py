# Adds the soldier's direction clips to ArenaSoldier_<Gender>.glb, made from the clips already in it, so no Blender
# or source .blend is needed:
#   RunBack, CrouchBack     the Run and CrouchWalk cycles played backwards: a backpedal
#   RunLeft, RunRight,      the same cycles with each thigh's swing turned a quarter round the body's up axis, so
#   CrouchLeft, CrouchRight the legs step sideways while the body keeps facing forward
# The sideways swing is cut to SIDE of the forward one so the inner leg does not cross the other.
# Run with plain Python after tools/import-arena-rig.py (which rewrites both files): python tools/build-move-clips.py
# Running it again replaces the clips it added before. ArenaSoldier.rig.json lists them as clips and loops.
import json, math, struct
from pathlib import Path

dest = Path(__file__).resolve().parents[1] / 'maps/midway/characters'
SIDE = .6
BASES = dict(Run='Run', Crouch='CrouchWalk')
MADE = [f'{p}{d}' for p in BASES for d in ('Back', 'Left', 'Right')]


def qmul(a, b):
    ax, ay, az, aw = a; bx, by, bz, bw = b
    return (aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx,
            aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz)
def qinv(q): return (-q[0], -q[1], -q[2], q[3])
def qrot(q, v): return qmul(qmul(q, (*v, 0)), qinv(q))[:3]
def qaxis(axis, angle):
    s = math.sin(angle / 2); return (axis[0] * s, axis[1] * s, axis[2] * s, math.cos(angle / 2))
def qscale(q, k):
    # The rotation q, k of the way from none.
    if q[3] < 0: q = tuple(-c for c in q)
    angle = 2 * math.acos(max(-1, min(1, q[3]))); s = math.sin(angle / 2)
    if s < 1e-6: return (0, 0, 0, 1)
    return qaxis((q[0] / s, q[1] / s, q[2] / s), angle * k)


def load(path):
    data = path.read_bytes()
    n = struct.unpack_from('<I', data, 12)[0]
    gltf = json.loads(data[20:20 + n])
    at = 20 + n; m = struct.unpack_from('<I', data, at)[0]
    return gltf, bytearray(data[at + 8:at + 8 + m])

def save(path, gltf, bin_):
    while len(bin_) % 4: bin_.append(0)
    gltf['buffers'][0]['byteLength'] = len(bin_)
    text = json.dumps(gltf, separators=(',', ':')).encode()
    text += b' ' * (-len(text) % 4)
    out = struct.pack('<III', 0x46546C67, 2, 28 + len(text) + len(bin_))
    out += struct.pack('<II', len(text), 0x4E4F534A) + text + struct.pack('<II', len(bin_), 0x004E4942) + bin_
    path.write_bytes(out)

WIDTH = dict(SCALAR=1, VEC3=3, VEC4=4)
def read(gltf, bin_, index):
    acc = gltf['accessors'][index]; view = gltf['bufferViews'][acc['bufferView']]
    w = WIDTH[acc['type']]; start = view.get('byteOffset', 0) + acc.get('byteOffset', 0)
    flat = struct.unpack_from(f'<{acc["count"] * w}f', bin_, start)
    return [tuple(flat[i * w:(i + 1) * w]) for i in range(acc['count'])]

def write(gltf, bin_, values, kind):
    while len(bin_) % 4: bin_.append(0)
    flat = [c for v in values for c in v]
    gltf['bufferViews'].append(dict(buffer=0, byteOffset=len(bin_), byteLength=4 * len(flat)))
    bin_ += struct.pack(f'<{len(flat)}f', *flat)
    acc = dict(bufferView=len(gltf['bufferViews']) - 1, componentType=5126, count=len(values), type=kind)
    if kind == 'VEC3': acc['min'] = [min(v[i] for v in values) for i in range(3)]; acc['max'] = [max(v[i] for v in values) for i in range(3)]
    gltf['accessors'].append(acc)
    return len(gltf['accessors']) - 1


def build(path):
    gltf, bin_ = load(path)
    gltf['animations'] = [a for a in gltf['animations'] if a['name'] not in MADE]
    nodes = gltf['nodes']; names = [n.get('name') for n in nodes]
    parent = {c: i for i, n in enumerate(nodes) for c in n.get('children', [])}
    def rest(i): return tuple(nodes[i].get('rotation', (0, 0, 0, 1)))
    def world(i): return rest(i) if i not in parent else qmul(world(parent[i]), rest(i))
    thighs = [names.index('THIGH.L'), names.index('THIGH.R')]
    by_name = {a['name']: a for a in gltf['animations']}
    for prefix, base in BASES.items():
        clip = by_name[base]
        # Back: each channel's keys in reverse order on the same times.
        back = dict(name=prefix + 'Back', channels=[], samplers=[])
        for ch in clip['channels']:
            s = clip['samplers'][ch['sampler']]; acc = gltf['accessors'][s['output']]
            out = write(gltf, bin_, read(gltf, bin_, s['output'])[::-1], acc['type'])
            back['samplers'].append(dict(input=s['input'], interpolation=s['interpolation'], output=out))
            back['channels'].append(dict(sampler=len(back['samplers']) - 1, target=ch['target']))
        gltf['animations'].append(back)
        # Left and right: the thighs' swing, measured from rest in the parent's frame, turned round the up axis.
        # The model faces -Z with +Y up, so a quarter turn anticlockwise from above carries forward to the left.
        for side, angle in (('Left', math.pi / 2), ('Right', -math.pi / 2)):
            made = dict(name=prefix + side, channels=[], samplers=[])
            for ch in clip['channels']:
                s = dict(clip['samplers'][ch['sampler']]); node = ch['target']['node']
                if node in thighs and ch['target']['path'] == 'rotation':
                    up = qrot(qinv(world(parent[node])), (0, 1, 0))
                    turn = qaxis(up, angle); r0 = rest(node)
                    keys = [qmul(qscale(qmul(qmul(turn, qmul(r, qinv(r0))), qinv(turn)), SIDE), r0) for r in read(gltf, bin_, s['output'])]
                    s['output'] = write(gltf, bin_, keys, 'VEC4')
                made['samplers'].append(s)
                made['channels'].append(dict(sampler=len(made['samplers']) - 1, target=ch['target']))
            gltf['animations'].append(made)
    save(path, gltf, bin_)
    return [a['name'] for a in gltf['animations']]


lists = {g: build(dest / f'ArenaSoldier_{g}.glb') for g in ('Male', 'Female')}
if lists['Male'] != lists['Female']: raise SystemExit('The two soldiers have different clip lists')
rig_path = dest / 'ArenaSoldier.rig.json'; rig = json.loads(rig_path.read_text())
rig['clips'] = lists['Male']
rig['loops'] = [n for n in rig['loops'] if n not in MADE] + MADE
note = '; direction clips (backpedal, strafe) made from Run and CrouchWalk by tools/build-move-clips.py'
rig['modifications'] = rig['modifications'].replace(note, '') + note
rig_path.write_text(json.dumps(rig, indent=2))
print('CLIPS', lists['Male'])
