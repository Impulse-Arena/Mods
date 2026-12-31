# Bakes extra display stances of the arena soldier from the source rig, for the lobby line-up.
# Run with Blender in background mode: blender -b --python tools/import-arena-stances.py [-- --preview DIR]
# The standing model (ArenaSoldier_<Gender>.obj) still comes from import-arena-players.py; every stance
# here reuses that model's centre and scale so all of them stand on the same feet origin.
import bpy, json, math, sys
from pathlib import Path
from mathutils import Matrix, Vector

# The author's pack is unpacked in the game's checkout, artifacts/asset-import (its folder: IMPULSE_ARENA, or beside this repository).
mod = Path(__file__).resolve().parents[1]
root = Path(__import__('os').environ.get('IMPULSE_ARENA') or mod.parents[2]/'ImpluseArena')
source = root / 'artifacts/asset-import/low-poly-soldier/low_poly_soldier'
dest = mod/'maps/midway/characters'
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
preview = Path(argv[argv.index('--preview') + 1]) if '--preview' in argv else None
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))  # right, forward, up in the source file


class Rig:
    def __init__(self, gender):
        self.gender = gender
        self.arm = bpy.data.objects['Soldier_' + gender]
        self.mesh = bpy.data.objects['Soldier_' + gender + '_Mesh']
        self.aim = bpy.data.objects['Aim_Control_' + gender]
        self.left = bpy.data.objects[gender + ('_IK_HAND.L' if gender == 'Male' else '_IK_HAND.L.')]
        self.right = bpy.data.objects[gender + '_IK_HAND.R']
        self.launcher = bpy.data.objects['Grenade_Launcher'].copy()
        self.launcher.data = bpy.data.objects['Grenade_Launcher'].data.copy()
        bpy.context.collection.objects.link(self.launcher)
        self.launcher.matrix_world = bpy.data.objects['Assault_Rifle'].matrix_world.copy()
        if gender == 'Female': self.launcher.location.x -= 6
        bpy.context.view_layer.update()

    def frame(self, frame):
        # Sample the author's walk cycle, then detach it so the pose can be edited freely.
        self.arm.animation_data.action = self.action
        bpy.context.scene.frame_set(frame)
        self.arm.animation_data.action = None
        bpy.context.view_layer.update()

    def bone(self, name, move=(0, 0, 0), pitch=0, roll=0, yaw=0):
        pose = self.arm.pose.bones[name]
        space = self.arm.matrix_world.to_3x3().inverted()
        m = pose.matrix.copy(); at = m.translation.copy()
        turn = Matrix.Rotation(math.radians(yaw), 4, space @ Z) @ Matrix.Rotation(math.radians(pitch), 4, space @ X) @ Matrix.Rotation(math.radians(roll), 4, space @ Y)
        m = Matrix.Translation(at + space @ Vector(move)) @ turn @ Matrix.Translation(-at) @ m
        pose.matrix = m
        bpy.context.view_layer.update()

    def group(self, objects, move=(0, 0, 0), pitch=0, yaw=0, roll=0, pivot=None):
        pivot = (pivot or self.aim).matrix_world.translation.copy()
        turn = Matrix.Rotation(math.radians(yaw), 4, Z) @ Matrix.Rotation(math.radians(pitch), 4, X) @ Matrix.Rotation(math.radians(roll), 4, Y)
        change = Matrix.Translation(pivot + Vector(move)) @ turn @ Matrix.Translation(-pivot)
        # Parents first, so a child is not moved twice.
        world = {o: change @ o.matrix_world for o in objects}
        for o in sorted(objects, key=lambda o: 0 if o.parent not in objects else 1):
            o.matrix_world = world[o]; bpy.context.view_layer.update()

    # Arms, hands and launcher move as one piece; the ribs copy the aim rotation.
    def weapon(self, **change): self.group([self.aim, self.left, self.right, self.launcher], **change)
    def body(self, move): self.bone('ABD', move=move); self.weapon(move=move)


def fire(r):
    r.bone('IK_FOOT.L', move=(0, .55, 0)); r.bone('IK_FOOT.R', move=(0, -.6, 0), yaw=-25)
    r.body((0, -.15, -.2)); r.bone('ABD', pitch=-8); r.weapon(pitch=10)

def crouch(r):
    r.bone('IK_FOOT.L', move=(0, .5, 0)); r.bone('IK_FOOT.R', move=(0, -.75, 0), yaw=-30)
    r.body((0, -.1, -1.0)); r.bone('ABD', pitch=12); r.weapon(pitch=-4)

def air(r):
    # Rocket jump: knees tucked, body pitched forward, launcher pointed back at the ground.
    r.bone('IK_FOOT.L', move=(0, .35, 1.05), pitch=-35); r.bone('IK_FOOT.R', move=(0, -.85, .7), pitch=-60)
    r.bone('ABD', pitch=22); r.weapon(move=(0, .25, -.15), pitch=-48)

def blast(r):
    # Air blast: lunge with the off hand thrust out, launcher held back at the hip.
    r.bone('IK_FOOT.L', move=(0, .9, 0)); r.bone('IK_FOOT.R', move=(0, -.7, 0), yaw=-35)
    r.body((0, .3, -.45)); r.bone('ABD', pitch=14)
    r.group([r.right, r.launcher], move=(.15, -.55, -.55), pitch=-12)
    r.group([r.left], move=(.25, .55, .15))

def victory(r):
    r.bone('IK_FOOT.L', move=(-.25, 0, 0)); r.bone('IK_FOOT.R', move=(.25, 0, 0))
    r.group([r.right, r.launcher], move=(.2, -.5, .9), pitch=62)
    r.group([r.left], move=(-.75, -.9, 1.75))
    r.bone('HEAD', pitch=12)

def run(r):
    r.frame(5); r.bone('ABD', pitch=10); r.weapon(move=(0, .1, -.1), pitch=-14, yaw=14)

def skyward(r):
    # Tracking an airborne target: wide brace, launcher pitched high.
    r.bone('IK_FOOT.L', move=(-.3, .35, 0)); r.bone('IK_FOOT.R', move=(.3, -.45, 0), yaw=-20)
    r.body((0, -.2, -.3)); r.bone('ABD', pitch=-14); r.weapon(pitch=38); r.bone('HEAD', pitch=18)

STANCES = dict(Fire=fire, Crouch=crouch, Air=air, Blast=blast, Victory=victory, Run=run, Skyward=skyward)


def convert(v): return Vector((v.x, v.z, -v.y))

def parts(rig):
    deps = bpy.context.evaluated_depsgraph_get()
    for obj in (rig.mesh, rig.launcher):
        evaluated = obj.evaluated_get(deps); mesh = evaluated.to_mesh(); mesh.calc_loop_triangles()
        yield obj, mesh, [convert(obj.matrix_world @ v.co) for v in mesh.vertices]
        evaluated.to_mesh_clear()

def export(rig, name, centre, scale):
    lines = ['mtllib ArenaSoldier_' + rig.gender + '.mtl']; index = 1
    for obj, mesh, coords in parts(rig):
        normals = obj.matrix_world.to_3x3().inverted().transposed()
        for triangle in mesh.loop_triangles:
            face = []
            for loop_i in triangle.loops:
                loop = mesh.loops[loop_i]; v = (coords[loop.vertex_index] - centre) * scale
                normal = convert(normals @ loop.normal).normalized()
                uv = mesh.uv_layers.active.data[loop_i].uv if mesh.uv_layers.active else (0, 0)
                lines += ['v %.6f %.6f %.6f' % tuple(v), 'vt %.6f %.6f' % tuple(uv), 'vn %.6f %.6f %.6f' % tuple(normal)]
                face.append(f'{index}/{index}/{index}'); index += 1
            lines += ['usemtl ' + ('Soldier' if obj == rig.mesh else 'Gear'), 'f ' + ' '.join(face)]
    (dest / (name + '.obj')).write_text('\n'.join(lines) + '\n')

def shot(rig, name):
    scene = bpy.context.scene
    camera = bpy.data.objects.get('Stance preview') or bpy.data.objects.new('Stance preview', bpy.data.cameras.new('Stance preview'))
    if camera.name not in scene.collection.objects: scene.collection.objects.link(camera)
    target = rig.arm.matrix_world.translation + Vector((0, 0, -.3))
    camera.location = target + Vector((5.5, 8.5, 1.5))
    camera.rotation_euler = (target - camera.location).to_track_quat('-Z', 'Y').to_euler()
    scene.camera = camera; scene.render.engine = 'BLENDER_WORKBENCH'
    scene.render.resolution_x = scene.render.resolution_y = 420
    for o in bpy.data.objects:
        if o.type == 'MESH': o.hide_render = o not in (rig.mesh, rig.launcher)
    scene.render.filepath = str(preview / (name + '.png')); bpy.ops.render.render(write_still=True)


def load(gender):
    # Reload per pose: every one starts from the untouched source file.
    bpy.ops.wm.open_mainfile(filepath=str(source / 'soldier.blend'), load_ui=False, use_scripts=False)
    bpy.context.view_layer.update()
    rig = Rig(gender); rig.action = rig.arm.animation_data.action
    return rig

def frame_of(rig):
    # Centre and scale of the standing model, in the exported Y-up space.
    body = next(parts(rig))[2]
    lo = Vector([min(v[i] for v in body) for i in range(3)]); hi = Vector([max(v[i] for v in body) for i in range(3)])
    return (lo + hi) / 2, 1.8 / (hi.y - lo.y)


# import-arena-rig.py imports this file for the rig and the poses, without re-baking the static meshes.
if __name__ == '__main__':
    manifest = []
    for gender in ('Male', 'Female'):
        for stance, pose in STANCES.items():
            rig = load(gender)
            centre, scale = frame_of(rig)
            rig.frame(0); pose(rig)
            name = f'ArenaSoldier_{gender}_{stance}'
            export(rig, name, centre, scale)
            if preview: preview.mkdir(parents=True, exist_ok=True); shot(rig, name)
            manifest.append(dict(model=name, source='soldier.blend', mesh=rig.mesh.name, stance=stance,
                                 modifications='Source rig posed by tools/import-arena-stances.py; triangulated; standing model centre and 1.8m scale; Z-up to Y-up'))
            print('STANCE', name)
    (dest / 'stance-manifest.json').write_text(json.dumps(manifest, indent=2))
