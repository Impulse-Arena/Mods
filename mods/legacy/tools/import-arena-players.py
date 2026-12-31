import bpy, json
from pathlib import Path
from mathutils import Vector
# The author's pack is unpacked in the game's checkout, artifacts/asset-import (its folder: IMPULSE_ARENA, or beside this repository).
mod=Path(__file__).resolve().parents[1]
root=Path(__import__('os').environ.get('IMPULSE_ARENA') or mod.parents[2]/'ImpluseArena')
source=root/'artifacts/asset-import/low-poly-soldier/low_poly_soldier'
dest=mod/'maps/midway/characters'; dest.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(source/'soldier.blend'),load_ui=False,use_scripts=False)
bpy.context.view_layer.update()
for image in bpy.data.images:
 if image.name in ['soldier.png','gear.png']:
  import shutil; shutil.copy2(source/image.name,dest/image.name)
manifest=[]
for gender in ['Male','Female']:
 objects=[bpy.data.objects['Soldier_'+gender+'_Mesh']]
 launcher=bpy.data.objects['Grenade_Launcher'].copy()
 launcher.data=bpy.data.objects['Grenade_Launcher'].data.copy()
 bpy.context.collection.objects.link(launcher)
 launcher.matrix_world=bpy.data.objects['Assault_Rifle'].matrix_world.copy()
 if gender=='Female': launcher.location.x-=6
 objects.append(launcher)
 deps=bpy.context.evaluated_depsgraph_get()
 parts=[]; points=[]
 for obj in objects:
  evaluated=obj.evaluated_get(deps); mesh=evaluated.to_mesh(); mesh.calc_loop_triangles()
  coords=[obj.matrix_world@v.co for v in mesh.vertices]
  coords=[Vector((v.x,v.z,-v.y)) for v in coords]
  if obj==objects[0]: points.extend(coords)
  parts.append((obj,evaluated,mesh,coords))
 lo=Vector(tuple(min(v[i] for v in points) for i in range(3))); hi=Vector(tuple(max(v[i] for v in points) for i in range(3)))
 centre=(lo+hi)/2; scale=1.8/(hi.y-lo.y)
 print('EXPORT',gender,'bounds',list(lo),list(hi),'runtime_width',(hi.x-lo.x)*scale)
 name='ArenaSoldier_'+gender
 lines=['mtllib '+name+'.mtl']; index=1
 for obj,evaluated,mesh,coords in parts:
  for triangle in mesh.loop_triangles:
   face=[]
   for loop_i in triangle.loops:
    loop=mesh.loops[loop_i]; v=(coords[loop.vertex_index]-centre)*scale
    normal=obj.matrix_world.to_3x3().inverted().transposed()@loop.normal
    normal=Vector((normal.x,normal.z,-normal.y)).normalized()
    uv=mesh.uv_layers.active.data[loop_i].uv if mesh.uv_layers.active else (0,0)
    lines.append('v %.8f %.8f %.8f'%tuple(v)); lines.append('vt %.8f %.8f'%tuple(uv)); lines.append('vn %.8f %.8f %.8f'%tuple(normal)); face.append(f'{index}/{index}/{index}'); index+=1
   lines.append('usemtl '+('Soldier' if obj==objects[0] else 'Gear')); lines.append('f '+' '.join(face))
  evaluated.to_mesh_clear()
 (dest/(name+'.obj')).write_text('\n'.join(lines)+'\n')
 (dest/(name+'.mtl')).write_text('newmtl Soldier\nKa 1 1 1\nKd 1 1 1\nKs 0 0 0\nd 1\nillum 2\nmap_Kd soldier.png\n\nnewmtl Gear\nKa 1 1 1\nKd 1 1 1\nKs 0 0 0\nd 1\nillum 2\nmap_Kd gear.png\n')
 manifest.append(dict(model=name,source='soldier.blend',mesh=objects[0].name,height=1.8,width=(hi.x-lo.x)*scale,depth=(hi.z-lo.z)*scale,modifications='Evaluated existing rig pose; triangulated; centered; uniformly scaled to 1.8m; Z-up to Y-up; relative material paths'))
 bpy.data.objects.remove(launcher,do_unlink=True)
(dest/'import-manifest.json').write_text(json.dumps(manifest,indent=2))
