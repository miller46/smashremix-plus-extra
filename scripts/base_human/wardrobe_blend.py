"""Make a standalone static Blender collection and GLB from the decoded wardrobe."""
import json
import math
import os
from pathlib import Path
import struct
import sys

import bpy
from mathutils import Euler


def export(folder):
    assert os.environ.get('BLITZ_HEAVY_LOCK_HELD')=='1'
    samples = json.loads((folder/'geometry.json').read_bytes())
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = 'W01   /   Off the rack'
    collections = {}
    for title in ('Core','Tall','Stout','Accessories'):
        col = bpy.data.collections.new(title)
        scene.collection.children.link(col)
        collections[title] = col
    materials = {}
    for i,(name,faces) in enumerate(samples.items()):
        vertices,indices,polys,tints = [],{ },[],[]
        for section,points,tint in faces:
            tri = []
            for x,y,z in points:
                key = (section,x,y,z)
                if key not in indices:
                    indices[key] = len(vertices)
                    vertices.append((x/300,-z/300,y/300))
                tri.append(indices[key])
            polys.append(tri)
            tints.append(bytes(tint).hex())
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(vertices,[],polys)
        mesh.update()
        assert not mesh.validate() and all(p.area>0 for p in mesh.polygons),name
        slots = {}
        for poly,tint in zip(mesh.polygons,tints,strict=True):
            if tint not in materials:
                mat = bpy.data.materials.new('Thread '+tint[:6])
                mat.diffuse_color = tuple((v/255)**2.2 for v in bytes.fromhex(tint))
                mat.use_nodes = True
                shader = mat.node_tree.nodes.get('Principled BSDF')
                shader.inputs['Base Color'].default_value = mat.diffuse_color
                shader.inputs['Roughness'].default_value = .86
                materials[tint] = mat
            if tint not in slots:
                slots[tint] = len(mesh.materials)
                mesh.materials.append(materials[tint])
            poly.material_index = slots[tint]
        obj = bpy.data.objects.new(name,mesh)
        if ' ' in name:
            group = name.split()[-1]
            obj.location = ((i//3-3)*1.61,0,1.08-(i%3)*1.04)
        else:
            group = 'Accessories'
            obj.location = ((len(collections[group].objects)-2)*1.4,0,-1.48)
        collections[group].objects.link(obj)
    # Front orthographic view, with the same flat material colors as the print sheet.
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type!='VIEW_3D':
                continue
            view = area.spaces.active
            view.overlay.show_overlays = False
            view.shading.color_type = 'MATERIAL'
            view.shading.light = 'FLAT'
            view.region_3d.view_perspective = 'ORTHO'
            view.region_3d.view_rotation = Euler((math.pi/2,0,0)).to_quaternion()
            view.region_3d.view_distance = 8.8
            view.region_3d.view_location = (0,0,0)
    scene['notes'] = 'Seven independent clothing cuts in three sizes, plus five standalone props.'
    bpy.context.preferences.filepaths.save_version = 0
    blend = folder/'Wardrobe-W01.blend'
    glb = folder/'Wardrobe-W01.glb'
    bpy.ops.wm.save_as_mainfile(filepath=str(blend),compress=True)
    bpy.ops.wm.open_mainfile(filepath=str(blend),load_ui=False,use_scripts=False)
    assert {a.name:len(a.data.polygons) for a in bpy.context.scene.objects}=={k:len(f) for k,f in samples.items()}
    assert not bpy.data.actions and not bpy.data.armatures
    bpy.ops.export_scene.gltf(filepath=str(glb),export_format='GLB',export_animations=False)
    data = glb.read_bytes()
    assert data[:4]==b'glTF' and struct.unpack_from('<I',data,8)[0]==len(data)
    info = json.loads(data[20:20+struct.unpack_from('<I',data,12)[0]])
    assert not info.get('animations') and not info.get('skins')
    counts = {m['name']:sum(info['accessors'][p['indices']]['count']//3 for p in m['primitives'])
              for m in info['meshes']}
    assert counts=={k:len(f) for k,f in samples.items()}
    print('Reopened Blender collection and checked GLB',len(counts),'objects',sum(counts.values()),'triangles')


if __name__=='__main__':
    export(Path(sys.argv[sys.argv.index('--')+1]).resolve())
