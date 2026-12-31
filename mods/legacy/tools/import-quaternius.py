from pathlib import Path
import math, re, shutil, json
root = Path(__file__).resolve().parents[1]
source = root / 'artifacts/asset-import'
manifest=[]
for pack,names in [('essentials',['Prop_Crate_Large']),('megakit',['Platform_Metal'])]:
    src = source/'models' if pack=='essentials' else source/'megakit/Modular SciFi MegaKit[Standard]'
    tex = source/'textures/Textures' if pack=='essentials' else src/'Textures'
    dest=root/'maps/midway/quaternius'/pack
    dest.mkdir(parents=True,exist_ok=True)
    shutil.copy2(src/'License_Standard.txt',dest/'License_Standard.txt')
    for name in names:
        obj=next((src/'OBJ').rglob(name+'.obj'))
        lines=obj.read_text().splitlines()
        if name.startswith('Wall'):
            rotated=[]
            for l in lines:
                if l.startswith(('v ','vn ')):
                    token,x,y,z=l.split()[:4]; l=f'{token} {z} {y} {-float(x)}'
                rotated.append(l)
            lines=rotated
        if name.startswith('Gun_'):
            rotated=[]
            for l in lines:
                if l.startswith(('v ','vn ')):
                    token,x,y,z=l.split()[:4]; l=f'{token} {-float(z)} {y} {x}'
                rotated.append(l)
            lines=rotated
        verts=[list(map(float,l.split()[1:4])) for l in lines if l.startswith('v ')]
        lo=[min(v[i] for v in verts) for i in range(3)]; hi=[max(v[i] for v in verts) for i in range(3)]
        centre=[(lo[i]+hi[i])/2 for i in range(3)]; half=[max(.00001,(hi[i]-lo[i])/2) for i in range(3)]
        out=[]
        for l in lines:
            if l.startswith('f '):
                face=l.split()[1:]
                out.extend('f '+' '.join((face[0],face[i],face[i+1])) for i in range(1,len(face)-1))
                continue
            if l.startswith('v '):
                v=list(map(float,l.split()[1:4])); l='v '+' '.join(f'{(v[i]-centre[i])/half[i]:.8f}' for i in range(3))
            elif l.startswith('vn '):
                v=list(map(float,l.split()[1:4])); n=[v[i]*half[i] for i in range(3)]; length=math.sqrt(sum(x*x for x in n)) or 1
                l='vn '+' '.join(f'{x/length:.8f}' for x in n)
            out.append(l)
        (dest/(name+'.obj')).write_text('\n'.join(out)+'\n')
        mtl=[]
        for l in obj.with_suffix('.mtl').read_text().splitlines():
            # Only the models the game places are imported, and only their diffuse maps: the native loader reads no normal maps.
            if l.startswith('map_') and not l.startswith('map_Kd'): continue
            if l.startswith('map_'):
                token=l.split()[0]; filename=re.split(r'[/\\]',l)[-1]
                shutil.copy2(tex/filename,dest/filename)
                l=token+' '+filename
            mtl.append(l)
        (dest/(name+'.mtl')).write_text('\n'.join(mtl)+'\n')
        manifest.append(dict(pack=pack,model=name,original_min=lo,original_max=hi,modification='Triangulated; centered and normalized vertices to [-1,1]; adjusted normals; relative texture paths'))
(root/'tools/characters/quaternius-import-manifest.json').write_text(json.dumps(manifest,indent=2))
print('Imported',len(manifest),'CC0 meshes and their texture dependencies')
