# Exports the arena soldier as skinned models that share one skeleton, listed in ArenaSoldier.rig.json:
#   ArenaSoldier_<Gender>.glb             the body, with every clip: the author's walk cycle, cycles built on it,
#                                          and the display stances of import-arena-stances.py
#   ArenaSoldier_<Gender>_Pack.glb        the backpack, split from the body so it can wear its own colour
#   ArenaSoldier_<Gender>_Gun_<Name>.glb  each of the author's guns, held where the rig holds its rifle
# The parts carry no clips of their own: the game plays the body's clips on them, so they move as one.
# Run with Blender in background mode: blender -b --python tools/import-arena-rig.py
# The source rig is driven by IK targets outside the armature, so every clip is sampled from the evaluated rig
# and keyed onto a plain copy of the skeleton. The gun rides its own WEAPON bone. Centre, scale and axes
# match the static ArenaSoldier_<Gender>.obj, so either model stands on the same origin.
import bpy, bmesh, importlib, json, struct, sys
from pathlib import Path
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
S = importlib.import_module('import-arena-stances')
FPS = 30
WALK = range(5, 26)  # the author's loop; frame 25 repeats frame 5
GUNS = ['Grenade_Launcher', 'Assault_Rifle', 'Sniper_Rifle', 'Shotgun', 'Machinegun', 'Submachinegun', 'Machine_Pistol', 'Pistol']
FEET = ('IK_FOOT.L', 'IK_FOOT.R')
# How much further each foot swings in the run than in the walk it is built from.
RUN_STRIDE = 1.45


def capture(rig):
    bpy.context.view_layer.update()
    world = rig.arm.matrix_world
    return {b.name: world @ b.matrix for b in rig.arm.pose.bones}, rig.launcher.matrix_world.copy()

def idle(rig): return [capture(rig)] * 2

def pose(stance):
    def frames(rig):
        rig.frame(0); S.STANCES[stance](rig)
        return [capture(rig)] * 2
    return frames

def walk(rig):
    frames = []
    for f in WALK: rig.frame(f); frames.append(capture(rig))
    return frames

def foot(rig, name): return (rig.arm.matrix_world @ rig.arm.pose.bones[name].matrix).translation.copy()

def run(rig):
    # The walk cycle made into a run: the body leans forward and sinks so the legs can reach, each foot swings
    # further fore and aft and lifts higher, and the launcher drops across the chest.
    middle = {}; floor = {}
    for name in FEET:
        seen = []
        for f in WALK: rig.frame(f); seen.append(foot(rig, name))
        middle[name] = sum(p.y for p in seen) / len(seen); floor[name] = min(p.z for p in seen)
    rig.weapon(move=(0, .1, -.35), pitch=-14, yaw=14)
    frames = []
    for f in WALK:
        rig.frame(f)
        for name in FEET:
            at = foot(rig, name)
            rig.bone(name, move=(0, (at.y - middle[name]) * (RUN_STRIDE - 1), (at.z - floor[name]) * .8))
        rig.bone('ABD', move=(0, 0, -.25), pitch=10)
        frames.append(capture(rig))
    return frames

def crouch_walk(rig):
    # The walk cycle under the Crouch stance's dropped, forward-tipped body.
    rig.weapon(move=(0, -.1, -.9), pitch=-4)
    frames = []
    for f in WALK: rig.frame(f); rig.bone('ABD', move=(0, -.1, -.9), pitch=12); frames.append(capture(rig))
    return frames

CLIPS = dict(Idle=idle, Walk=walk, Run=run, CrouchWalk=crouch_walk, **{name: pose(name) for name in S.STANCES if name != 'Run'})
LOOPS = ['Walk', 'Run', 'CrouchWalk']


def rigid(m):
    location, rotation, _ = m.decompose()
    return Matrix.LocRotScale(location, rotation, None)

def depth(bone): return 0 if bone.parent is None else 1 + depth(bone.parent)

def material(name, image=None):
    m = bpy.data.materials.new(name); m.use_nodes = True
    shader = m.node_tree.nodes['Principled BSDF']; shader.inputs['Metallic'].default_value = 0; shader.inputs['Roughness'].default_value = 1
    if image:
        texture = m.node_tree.nodes.new('ShaderNodeTexImage'); texture.image = bpy.data.images[image]; texture.interpolation = 'Closest'
        m.node_tree.links.new(texture.outputs['Color'], shader.inputs['Base Color'])
    else: shader.inputs['Base Color'].default_value = (1, 1, 1, 1)
    return m

def islands(mesh):
    bm = bmesh.new(); bm.from_mesh(mesh); bm.verts.ensure_lookup_table()
    seen = set(); found = []
    for start in bm.verts:
        if start.index in seen: continue
        stack = [start]; island = []
        while stack:
            v = stack.pop()
            if v.index in seen: continue
            seen.add(v.index); island.append(v.index)
            stack.extend(e.other_vert(v) for e in v.link_edges)
        found.append(island)
    bm.free()
    return found

def keep(obj, wanted):
    bm = bmesh.new(); bm.from_mesh(obj.data); bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.index not in wanted], context='VERTS')
    bm.to_mesh(obj.data); bm.free()

def build(gender, clips):
    rig = S.load(gender)
    centre, scale = S.frame_of(rig)
    place = Matrix.Scale(scale, 4) @ Matrix.Translation(-Vector((centre.x, -centre.z, centre.y)))
    held = rig.launcher.matrix_world.copy()
    collection = bpy.context.collection

    arm = rig.arm.copy(); arm.data = rig.arm.data.copy(); arm.name = 'ArenaSoldier'; collection.objects.link(arm)
    arm.animation_data_clear(); arm.matrix_world = Matrix.Identity(4); arm.data.transform(place @ rig.arm.matrix_world)
    for bone in arm.pose.bones:
        for constraint in list(bone.constraints): bone.constraints.remove(constraint)
        bone.rotation_mode = 'QUATERNION'; bone.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='EDIT')
    for bone in arm.data.edit_bones: bone.use_connect = False
    weapon = arm.data.edit_bones.new('WEAPON'); weapon.head = (place @ held).translation; weapon.tail = weapon.head + Vector((0, .2, 0))
    weapon.parent = arm.data.edit_bones['ROOT']
    bpy.ops.object.mode_set(mode='OBJECT')
    arm.pose.bones['WEAPON'].rotation_mode = 'QUATERNION'
    deform = {b.name for b in arm.data.bones if b.use_deform}
    plain = material('ArenaPlain'); gear = material('ArenaGear', 'gear.png'); skin = material('ArenaSoldier', 'soldier.png')

    def part(name, source, world, look, bone=None):
        # A mesh on the shared skeleton. `bone` hangs the whole of it from one bone; otherwise it keeps its own weights.
        made = source.copy(); made.data = source.data.copy(); made.name = name; collection.objects.link(made)
        made.parent = None; made.matrix_world = Matrix.Identity(4); made.data.transform(place @ world)
        for modifier in list(made.modifiers): made.modifiers.remove(modifier)
        if bone:
            made.vertex_groups.clear(); made.vertex_groups.new(name=bone).add(range(len(made.data.vertices)), 1, 'REPLACE')
        else:
            for group in list(made.vertex_groups):
                if group.name not in deform: made.vertex_groups.remove(group)
        made.data.materials.clear(); made.data.materials.append(look)
        made.modifiers.new('Armature', 'ARMATURE').object = arm; made.parent = arm
        return made

    # The backpack is three loose pieces behind the ribs: a block and a canister either side of it.
    names = {g.index: g.name for g in rig.mesh.vertex_groups}
    packed = set()
    for island in islands(rig.mesh.data):
        weights = {names[g.group] for i in island for g in rig.mesh.data.vertices[i].groups if g.weight > 0 and names[g.group] in deform}
        behind = sum(rig.mesh.data.vertices[i].co.y for i in island) / len(island) < 0
        if weights <= {'RIBS.001', 'RIBS.002'} or (weights == {'RIBS'} and behind and len(island) <= 16): packed.update(island)
    if len(packed) != 36: raise SystemExit(f'{gender}: expected the 36-vertex backpack, found {len(packed)} vertices')
    body = part('ArenaSoldier_' + gender, rig.mesh, rig.mesh.matrix_world, skin)
    pack = part('Pack', rig.mesh, rig.mesh.matrix_world, plain)
    keep(body, set(range(len(rig.mesh.data.vertices))) - packed); keep(pack, packed)
    loose = sum(1 for v in body.data.vertices if not any(g.weight > 0 for g in v.groups))
    if loose: raise SystemExit(f'{gender}: {loose} vertices follow no deforming bone')

    # A carried flag is drawn by the game (client/src/modes.rs), not exported here.
    parts = dict(Pack=pack)
    for gun in GUNS: parts['Gun_' + gun] = part(gun, bpy.data.objects[gun], held, gear, 'WEAPON')

    order = sorted(arm.pose.bones, key=lambda b: depth(b.bone))
    rest = arm.data.bones['WEAPON'].matrix_local.copy()
    arm.animation_data_create()
    for name, frames in clips.items():
        keys = {b.name: [] for b in order}
        for bones, launcher in frames:
            for bone in order:
                bone.matrix = rigid(place @ launcher @ held.inverted() @ place.inverted()) @ rest if bone.name == 'WEAPON' else rigid(place @ bones[bone.name])
                bpy.context.view_layer.update()
            for bone in order:
                turn = bone.rotation_quaternion.copy(); track = keys[bone.name]
                if track and track[-1][1].dot(turn) < 0: turn.negate()
                track.append((bone.location.copy(), turn))
        action = bpy.data.actions.new(name)
        for bone, track in keys.items():
            for path, piece, size in (('location', 0, 3), ('rotation_quaternion', 1, 4)):
                for axis in range(size):
                    curve = action.fcurves.new(f'pose.bones["{bone}"].{path}', index=axis, action_group=bone)
                    for frame, key in enumerate(track): curve.keyframe_points.insert(frame, key[piece][axis]).interpolation = 'LINEAR'
        strip = arm.animation_data.nla_tracks.new(); strip.name = name; strip.strips.new(name, 0, action)
    for bone in arm.pose.bones: bone.matrix_basis = Matrix.Identity(4)

    bpy.context.scene.render.fps = FPS
    def export(mesh, path, animated):
        bpy.ops.object.select_all(action='DESELECT'); arm.select_set(True); mesh.select_set(True)
        bpy.ops.export_scene.gltf(filepath=str(path), export_format='GLB', use_selection=True, export_yup=True, export_apply=False,
            export_skins=True, export_def_bones=False, export_rest_position_armature=True, export_morph=False, export_tangents=False,
            export_animations=animated, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_frame_range=False,
            export_anim_slide_to_zero=True, export_optimize_animation_size=False, export_reset_pose_bones=True)
    path = S.dest / f'ArenaSoldier_{gender}.glb'
    export(body, path, True)
    for name, mesh in parts.items(): export(mesh, S.dest / f'ArenaSoldier_{gender}_{name}.glb', False)
    return path

def contents(path):
    data = path.read_bytes(); length = struct.unpack_from('<I', data, 12)[0]
    return json.loads(data[20:20 + length])


captured = {}
for gender in ('Male', 'Female'):
    captured[gender] = {}
    for name, frames in CLIPS.items(): captured[gender][name] = frames(S.load(gender)); print('CLIP', gender, name)

clips = None; stride = 0
for gender in ('Male', 'Female'):
    gltf = contents(build(gender, captured[gender]))
    names = [a['name'] for a in gltf['animations']]
    if clips not in (None, names): raise SystemExit('The two soldiers export different clip lists')
    clips = names
    # Ground covered by one walk loop: each foot is planted for half of it, sliding back its whole fore-aft travel.
    reach = [frame[0]['IK_FOOT.L'].translation.y for frame in captured[gender]['Walk']]
    centre, scale = S.frame_of(S.load(gender)); stride = (max(reach) - min(reach)) * scale * 2
    print('RIG', gender, len(gltf['skins'][0]['joints']), 'joints', names, 'stride', stride)

(S.dest / 'ArenaSoldier.rig.json').write_text(json.dumps(dict(
    source='soldier.blend', framesPerSecond=60, clips=clips, loops=LOOPS, guns=GUNS,
    walkSeconds=(len(WALK) - 1) / FPS, walkMetres=round(stride, 3), runMetres=round(stride * RUN_STRIDE, 3),
    modifications='Skinned export by tools/import-arena-rig.py; rig sampled onto a constraint-free skeleton; backpack split from the body; guns on a WEAPON bone; standing model centre and 1.8m scale; Z-up to Y-up'), indent=2))
