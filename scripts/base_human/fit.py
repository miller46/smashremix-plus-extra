"""Fit original body sections, reopen the saved fighter scene and pack that mesh."""
import hashlib
import json
from pathlib import Path
import struct

import bpy
from mathutils import Matrix, Vector

from seed import BASE, ROOT
from body import Model, color
from scripts.blitz_humanoid.rig import runtime_world_matrices
from scripts.blitz_humanoid.profile import read_donor, chain
from scripts.blitz_humanoid.model import build_model
from scripts.scorpion.source_contract import action_fingerprint


def write(path, obj):
    path.write_text(json.dumps(obj,indent=2,allow_nan=False)+'\n',encoding='utf8',newline='\n')


def badge(person):
    """Small woven chevron, packed with the Blender source."""
    im = bpy.data.images.new('Club patch', width=16,height=16,alpha=True)
    pixels = []
    for y in range(16):
        for x in range(16):
            d = abs(x-7.5)
            ink = '1a2237'
            if 1<y<14 and d<6 and d<y+1:
                ink = person['trim'] if 0<=y-d-4<3 or 0<=y-d-9<2 else '253249'
            pixels.extend(c/255 for c in color(ink))
    im.pixels[:] = pixels
    im.pack()
    return im


def author(rig, name, person, profile):
    mesh = bpy.data.meshes.new(name+' sections')
    obj = bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(obj)
    obj.parent = rig
    obj.modifiers.new('Rigid sections','ARMATURE').object = rig
    groups = [obj.vertex_groups.new(name=j['name']) for j in profile['joints']]
    conv = Matrix(profile['authoring_to_runtime']).to_4x4().inverted()
    rest = [conv @ m for m in runtime_world_matrices(profile)]
    faces = Model(person).faces
    vertices,owners,polys,indices = [],[],[],{}
    for j,points,_,_ in faces:
        poly = []
        for point in points:
            key = (j,*point)
            if key not in indices:
                indices[key] = len(vertices)
                owners.append(j)
                vertices.append(tuple(rest[j] @ Vector(point)))
            poly.append(indices[key])
        polys.append(poly)
    mesh.from_pydata(vertices,[],polys)
    mesh.update()
    for i,j in enumerate(owners):
        groups[j].add([i],1.,'REPLACE')
    uv = mesh.uv_layers.new(name='Club patch')
    palette = {}
    for poly,(_,_,rgba,coords) in zip(mesh.polygons,faces,strict=True):
        key = 'Patch' if coords else bytes(rgba).hex()
        if key not in palette:
            mat = bpy.data.materials.new(key)
            mat.diffuse_color = tuple((v/255)**2.2 for v in rgba)
            if coords:
                mat.use_nodes = True
                nodes = mat.node_tree.nodes
                tex = nodes.new('ShaderNodeTexImage')
                tex.image = badge(person)
                tex.interpolation = 'Closest'
                mat.node_tree.links.new(tex.outputs['Color'],nodes.get('Principled BSDF').inputs['Base Color'])
            palette[key] = len(mesh.materials)
            mesh.materials.append(mat)
        poly.material_index = palette[key]
        if coords:
            for i,st in zip(poly.loop_indices,coords):
                uv.data[i].uv = st
    return obj


def packed_source(obj,profile):
    mesh = obj.data
    conversion = Matrix(profile['authoring_to_runtime']).to_4x4()
    rest = [m.inverted() @ conversion for m in runtime_world_matrices(profile)]
    by_name = {j['name']:j['index'] for j in profile['joints']}
    groups = [by_name[g.name] for g in obj.vertex_groups]
    assert obj.parent.name=='HumanoidRig' and obj.matrix_local == Matrix.Identity(4)
    im = bpy.data.images['Club patch']
    assert im.packed_file and list(im.size)==[16,16]
    pixels = list(im.pixels)
    bits = bytearray()
    for y in reversed(range(16)):
        for x in range(16):
            k = (16*y+x)*4
            r,g,b = [round(c*31) for c in pixels[k:k+3]]
            bits.extend(struct.pack('>H',(r<<11)|(g<<6)|(b<<1)|1))
    tex = dict(width=16,height=16,rgba16=bytes(bits),extension='EXTEND',filter='Closest',alpha=False)
    result = []
    for poly in mesh.polygons:
        vs = [mesh.vertices[i] for i in poly.vertices]
        assert len(vs)==3 and all(len(v.groups)==1 and v.groups[0].weight==1. for v in vs)
        j, = {groups[v.groups[0].group] for v in vs}
        mat = mesh.materials[poly.material_index]
        row = dict(joint=j, vertices=[tuple(rest[j] @ v.co) for v in vs],
                   color=tuple(round(255*v**(1/2.2)) for v in mat.diffuse_color))
        if mat.name=='Patch':
            row.update(texture=tex,uv=[tuple(mesh.uv_layers.active.data[i].uv) for i in poly.loop_indices])
        result.append(row)
    return result


def fit(out, profile, load, save):
    lib = out/'shared'
    clips = json.loads((lib/'library.json').read_bytes())
    people = json.loads((BASE/'people.json').read_bytes())
    slots = json.loads((BASE/'bindings.json').read_bytes())
    _,donor,source = read_donor(ROOT/'smashremix/roms/original.z64')
    for name,person in people.items():
        assert name.isalpha() and set(person['overrides']) <= set(slots)
        path = out/'fighters'/name
        path.mkdir(parents=True, exist_ok=True)
        rig = load(BASE/'motions.blend')
        author(rig,name,person,profile)
        bindings = {}
        for slot,entry in slots.items():
            act = person['overrides'].get(slot,entry['action'])
            info = clips[act]
            base = clips[entry['action']]
            for key in ('loop','duration_ticks'):
                if base[key]!=info[key]:
                    raise ValueError((name,slot,key,'Event schedule needs a matching change'))
            # Taunts may change the acting beats. Only the cancel is an engine event.
            if slot=='TAUNT':
                assert base['markers']['CANCEL']==info['markers']['CANCEL']==60
            elif base['markers']!=info['markers']:
                raise ValueError((name,slot,'Move markers changed'))
            bindings[slot] = info
        for act in list(bpy.data.actions):
            if act.name not in {b['action'] for b in bindings.values()}:
                bpy.data.actions.remove(act)
        rig = save((path/(name.lower()+'.blend')).resolve())
        triangles = packed_source(bpy.data.objects[name],profile)
        main,model,report = build_model(profile,donor,source,triangles)
        assert len(report['joints_with_geometry'])==16 and len(report['textures'])==1
        assert chain(model,4) and chain(main,0x164)
        (path/'animations').mkdir(exist_ok=True)
        for slot,entry in bindings.items():
            act = entry['action']
            assert action_fingerprint(bpy.data.actions[act]) == entry['source'], (name,slot)
            data = (lib/(act+'.bin')).read_bytes()
            assert hashlib.sha256(data).hexdigest()==entry['sha256']
            (path/'animations'/(slot+'.bin')).write_bytes(data)
        (path/'main.bin').write_bytes(main)
        (path/'character.bin').write_bytes(model)
        write(path/'profile.json',profile)
        write(path/'animation_sources.json',bindings)
        write(path/'person.json',person)
        write(out/(name+'.json'),report)
        write(out/(name+'-source.json'),triangles_without_pixels(triangles))
        print(name, report['triangles'],len(model),'bytes',len(bindings),'reopened actions', flush=True)


def triangles_without_pixels(triangles):
    return [{k:v for k,v in row.items() if k!='texture'} for row in triangles]
