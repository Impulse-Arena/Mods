# Cuts the head off each exported soldier, for rail headshots, and makes loose guns (no Blender needed: it edits the exported models).
#   ArenaSoldier_<Gender>_Headless.glb  the body without its head: same skeleton, skin and clips, only fewer triangles
#   ArenaSoldier_<Gender>_Head.glb      the head on its own, unskinned and centred on itself, to be thrown as a prop
#   Loose_<Gun>.glb                    each gun the same way, dropped by a body that goes limp
# The head is every triangle whose corners all follow HEAD or VISOR alone; the collar that also follows the upper
# arms stays on the body as the stump. Run after import-arena-rig.py and build-move-clips.py:
#   python tools/split-soldier-head.py
import json, struct
from pathlib import Path

dest = Path(__file__).resolve().parents[1] / 'maps/midway/characters'


def read(path):
    data = path.read_bytes()
    length = struct.unpack_from('<I', data, 12)[0]
    gltf = json.loads(data[20:20 + length])
    start = 20 + length
    binary = data[start + 8:start + 8 + struct.unpack_from('<I', data, start)[0]]
    return gltf, bytearray(binary)


def write(path, gltf, binary):
    while len(binary) % 4: binary.append(0)
    gltf['buffers'] = [{'byteLength': len(binary)}]
    text = json.dumps(gltf, separators=(',', ':')).encode()
    text += b' ' * (-len(text) % 4)
    out = struct.pack('<III', 0x46546C67, 2, 28 + len(text) + len(binary))
    out += struct.pack('<II', len(text), 0x4E4F534A) + text + struct.pack('<II', len(binary), 0x004E4942) + bytes(binary)
    path.write_bytes(out)


def accessor(gltf, binary, index, fmt):
    a = gltf['accessors'][index]; view = gltf['bufferViews'][a['bufferView']]
    at = view.get('byteOffset', 0) + a.get('byteOffset', 0); size = struct.calcsize('<' + fmt)
    return [struct.unpack_from('<' + fmt, binary, at + k * size) for k in range(a['count'])]


def append(gltf, binary, values, fmt, kind, component, target=None):
    while len(binary) % 4: binary.append(0)
    at = len(binary)
    for v in values: binary.extend(struct.pack('<' + fmt, *v))
    view = {'buffer': 0, 'byteOffset': at, 'byteLength': len(binary) - at}
    if target: view['target'] = target
    gltf['bufferViews'].append(view)
    a = {'bufferView': len(gltf['bufferViews']) - 1, 'componentType': component, 'count': len(values), 'type': kind}
    if kind == 'VEC3' and fmt == '3f':
        a['min'] = [min(v[i] for v in values) for i in range(3)]; a['max'] = [max(v[i] for v in values) for i in range(3)]
    gltf['accessors'].append(a)
    return len(gltf['accessors']) - 1


def loose(source, triangles, path):
    # A prop: the given triangles of `source` with their own vertices, centred, with its material and texture only.
    gltf, binary = read(source)
    attributes = gltf['meshes'][0]['primitives'][0]['attributes']
    if triangles is None:
        corners = [c[0] for c in accessor(gltf, binary, gltf['meshes'][0]['primitives'][0]['indices'], 'H')]
        triangles = [corners[k:k + 3] for k in range(0, len(corners), 3)]
    used = sorted({c for t in triangles for c in t}); remap = {old: new for new, old in enumerate(used)}
    positions = accessor(gltf, binary, attributes['POSITION'], '3f')
    low = [min(positions[i][k] for i in used) for k in range(3)]; high = [max(positions[i][k] for i in used) for k in range(3)]
    centre = [(low[k] + high[k]) / 2 for k in range(3)]
    image = gltf['images'][0]; view = gltf['bufferViews'][image['bufferView']]
    png = binary[view.get('byteOffset', 0):view.get('byteOffset', 0) + view['byteLength']]
    made = {'asset': {'version': '2.0', 'generator': 'split-soldier-head.py'}, 'scene': 0, 'scenes': [{'nodes': [0]}],
            'nodes': [{'name': path.stem, 'mesh': 0}], 'bufferViews': [], 'accessors': [],
            'materials': gltf['materials'], 'textures': gltf['textures'], 'samplers': gltf['samplers']}
    out = bytearray()
    attrs = {'POSITION': append(made, out, [tuple(positions[i][k] - centre[k] for k in range(3)) for i in used], '3f', 'VEC3', 5126, 34962),
             'NORMAL': append(made, out, [accessor(gltf, binary, attributes['NORMAL'], '3f')[i] for i in used], '3f', 'VEC3', 5126, 34962),
             'TEXCOORD_0': append(made, out, [accessor(gltf, binary, attributes['TEXCOORD_0'], '2f')[i] for i in used], '2f', 'VEC2', 5126, 34962)}
    indices = append(made, out, [(remap[c],) for t in triangles for c in t], 'H', 'SCALAR', 5123, 34963)
    while len(out) % 4: out.append(0)
    made['bufferViews'].append({'buffer': 0, 'byteOffset': len(out), 'byteLength': len(png)}); out.extend(png)
    made['images'] = [{'bufferView': len(made['bufferViews']) - 1, 'mimeType': 'image/png', 'name': image.get('name', 'texture')}]
    made['meshes'] = [{'name': path.stem, 'primitives': [{'attributes': attrs, 'indices': indices, 'material': 0}]}]
    write(path, made, out)
    return [round(c, 4) for c in centre], [round((high[k] - low[k]) / 2, 4) for k in range(3)]


props = {}
for gender in ('Male', 'Female'):
    source = dest / f'ArenaSoldier_{gender}.glb'
    gltf, binary = read(source)
    primitive = gltf['meshes'][0]['primitives'][0]; attributes = primitive['attributes']
    joints = [gltf['nodes'][n]['name'] for n in gltf['skins'][0]['joints']]
    head_joints = {joints.index('HEAD'), joints.index('VISOR')}
    weights = zip(accessor(gltf, binary, attributes['JOINTS_0'], '4B'), accessor(gltf, binary, attributes['WEIGHTS_0'], '4f'))
    on_head = {i for i, (j, w) in enumerate(weights) if sum(wi for ji, wi in zip(j, w) if ji in head_joints) > .999}
    corners = [c[0] for c in accessor(gltf, binary, primitive['indices'], 'H')]
    triangles = [corners[k:k + 3] for k in range(0, len(corners), 3)]
    head = [t for t in triangles if all(c in on_head for c in t)]
    body = [t for t in triangles if not all(c in on_head for c in t)]
    if len(head) != 70: raise SystemExit(f'{gender}: expected the 70-triangle head, found {len(head)}')

    # The headless body: the same file with its triangle list swapped (the old one is left unused in the buffer).
    primitive['indices'] = append(gltf, binary, [(c,) for t in body for c in t], 'H', 'SCALAR', 5123, 34963)
    write(dest / f'ArenaSoldier_{gender}_Headless.glb', gltf, bytearray(binary))

    centre, half = loose(source, head, dest / f'ArenaSoldier_{gender}_Head.glb')
    props[f'ArenaSoldier_{gender}_Head'] = dict(centre=centre, half=half)
    print(gender, len(body), 'body triangles,', len(head), 'head triangles, head centre', [round(c, 3) for c in centre])

# The guns as loose props, dropped by a body that goes limp: one set, from the male soldier's (they are the same guns).
for gun in json.loads((dest / 'ArenaSoldier.rig.json').read_text())['guns']:
    centre, half = loose(dest / f'ArenaSoldier_Male_Gun_{gun}.glb', None, dest / f'Loose_{gun}.glb')
    props[f'Loose_{gun}'] = dict(centre=centre, half=half)
print(len(props), 'props')
