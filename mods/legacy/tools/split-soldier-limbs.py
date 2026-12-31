# The gore mod's pieces: each soldier cut into eleven loose pieces along its skeleton, each closed at the cut with a
# raw red cap, for ArenaGore to throw instead of a ragdoll. Reads the game's own exported soldiers and writes into the
# mod (nothing of the game's own is changed):
#   characters/Gore_<Gender>_<Piece>.glb   a piece, unskinned and centred on itself
#   assets/mods/gore/gore-pieces.json                             where each sat on the standing soldier, half size, mass
# A triangle goes to the piece whose bones carry most of its corners' weight.
#   python mods/gore/tools/split-soldier-limbs.py
import json, struct
from pathlib import Path

root = Path(__file__).resolve().parents[1]
source_dir = dest = root / 'maps/midway/characters'
dest.mkdir(parents=True, exist_ok=True)

PIECES = {  # piece: (bones, mass kg)
    'head': (['HEAD', 'VISOR'], 5), 'chest': (['RIBS', 'RIBS.001', 'RIBS.002'], 18), 'hips': (['ABD', 'ROOT'], 16),
    'upper_arm_l': (['UA.L'], 2.5), 'forearm_l': (['LA.L', 'HAND.L'], 2), 'upper_arm_r': (['UA.R'], 2.5), 'forearm_r': (['LA.R', 'HAND.R'], 2),
    'thigh_l': (['THIGH.L'], 8), 'shin_l': (['CALF.L', 'FOOT.L'], 5), 'thigh_r': (['THIGH.R'], 8), 'shin_r': (['CALF.R', 'FOOT.R'], 5),
}


def read(path):
    data = path.read_bytes()
    length = struct.unpack_from('<I', data, 12)[0]
    gltf = json.loads(data[20:20 + length]); start = 20 + length
    return gltf, bytearray(data[start + 8:start + 8 + struct.unpack_from('<I', data, start)[0]])


def write(path, gltf, binary):
    while len(binary) % 4: binary.append(0)
    gltf['buffers'] = [{'byteLength': len(binary)}]
    text = json.dumps(gltf, separators=(',', ':')).encode(); text += b' ' * (-len(text) % 4)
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


def cap(triangles, positions):
    # The open cut: edges only one triangle of the piece uses, fanned to their middle. Wound both ways (the material
    # is double-sided anyway), pushed a little inward so it reads as meat inside the armour.
    count = {}
    for t in triangles:
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            key = (min(a, b), max(a, b)); count[key] = count.get(key, 0) + 1
    edges = [e for e, n in count.items() if n == 1]
    if not edges: return [], []
    ends = {c for e in edges for c in e}
    mid = [sum(positions[c][k] for c in ends) / len(ends) for k in range(3)]
    verts = [tuple(mid)]; tris = []; index = {}
    for a, b in edges:
        for c in (a, b):
            if c not in index: index[c] = len(verts); verts.append(tuple(positions[c][k] * .92 + mid[k] * .08 for k in range(3)))
        tris.append((0, index[a], index[b]))
    return verts, tris


props = {}
for gender in ('Male', 'Female'):
    gltf, binary = read(source_dir / f'ArenaSoldier_{gender}.glb')
    prim = gltf['meshes'][0]['primitives'][0]; attrs = prim['attributes']
    joints = [gltf['nodes'][n]['name'] for n in gltf['skins'][0]['joints']]
    bone_piece = {joints.index(b): p for p, (bones, _) in PIECES.items() for b in bones if b in joints}
    positions = accessor(gltf, binary, attrs['POSITION'], '3f'); normals = accessor(gltf, binary, attrs['NORMAL'], '3f')
    uvs = accessor(gltf, binary, attrs['TEXCOORD_0'], '2f')
    weights = list(zip(accessor(gltf, binary, attrs['JOINTS_0'], '4B'), accessor(gltf, binary, attrs['WEIGHTS_0'], '4f')))
    corners = [c[0] for c in accessor(gltf, binary, prim['indices'], 'H')]
    owned = {p: [] for p in PIECES}
    for k in range(0, len(corners), 3):
        t = corners[k:k + 3]; score = {}
        for c in t:
            for j, w in zip(*weights[c]):
                if w > 0 and j in bone_piece: score[bone_piece[j]] = score.get(bone_piece[j], 0) + w
        owned[max(score, key=score.get) if score else 'chest'].append(t)
    image = gltf['images'][0]; view = gltf['bufferViews'][image['bufferView']]
    png = binary[view.get('byteOffset', 0):view.get('byteOffset', 0) + view['byteLength']]
    for piece, triangles in owned.items():
        used = sorted({c for t in triangles for c in t}); remap = {o: n for n, o in enumerate(used)}
        low = [min(positions[i][k] for i in used) for k in range(3)]; high = [max(positions[i][k] for i in used) for k in range(3)]
        centre = [(low[k] + high[k]) / 2 for k in range(3)]
        made = {'asset': {'version': '2.0', 'generator': 'split-soldier-limbs.py'}, 'scene': 0, 'scenes': [{'nodes': [0]}],
                'nodes': [{'name': piece, 'mesh': 0}], 'bufferViews': [], 'accessors': [], 'samplers': gltf['samplers'],
                'textures': gltf['textures'],
                'materials': gltf['materials'] + [{'name': 'Meat', 'doubleSided': True, 'pbrMetallicRoughness': {'baseColorFactor': [.55, .03, .02, 1], 'metallicFactor': 0, 'roughnessFactor': .35}}]}
        out = bytearray()
        skin = {'POSITION': append(made, out, [tuple(positions[i][k] - centre[k] for k in range(3)) for i in used], '3f', 'VEC3', 5126, 34962),
                'NORMAL': append(made, out, [normals[i] for i in used], '3f', 'VEC3', 5126, 34962),
                'TEXCOORD_0': append(made, out, [uvs[i] for i in used], '2f', 'VEC2', 5126, 34962)}
        primitives = [{'attributes': skin, 'indices': append(made, out, [(remap[c],) for t in triangles for c in t], 'H', 'SCALAR', 5123, 34963), 'material': 0}]
        cv, ct = cap(triangles, positions)
        if ct:
            meat = {'POSITION': append(made, out, [tuple(v[k] - centre[k] for k in range(3)) for v in cv], '3f', 'VEC3', 5126, 34962),
                    'NORMAL': append(made, out, [(0.0, 1.0, 0.0)] * len(cv), '3f', 'VEC3', 5126, 34962),
                    'TEXCOORD_0': append(made, out, [(0.0, 0.0)] * len(cv), '2f', 'VEC2', 5126, 34962)}
            primitives.append({'attributes': meat, 'indices': append(made, out, [(i,) for t in ct for i in t], 'H', 'SCALAR', 5123, 34963), 'material': 1})
        while len(out) % 4: out.append(0)
        made['bufferViews'].append({'buffer': 0, 'byteOffset': len(out), 'byteLength': len(png)}); out.extend(png)
        made['images'] = [{'bufferView': len(made['bufferViews']) - 1, 'mimeType': 'image/png', 'name': image.get('name', 'texture')}]
        made['meshes'] = [{'name': piece, 'primitives': primitives}]
        write(dest / f'Gore_{gender}_{piece}.glb', made, out)
        props[f'{gender}_{piece}'] = dict(centre=[round(c, 4) for c in centre], half=[round(max(.04, (high[k] - low[k]) / 2), 4) for k in range(3)], mass=PIECES[piece][1])
        print(gender, piece, len(triangles), 'triangles', len(ct), 'cap')
(root / 'gore-pieces.json').write_text(json.dumps(props, indent=1))
