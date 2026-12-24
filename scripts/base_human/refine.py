"""Second pass on the shared poses, in the editable library before export."""
from math import pi,sin

import bpy
from mathutils import Matrix,Vector

from scripts.blitz_humanoid.rig import runtime_world_matrices
from scripts.ninja_gait_pose import Fighter, ease, rot, X, Y, Z
from scripts.scorpion.pose import blend
from scripts.ninja_gait_export import sample


class Human(Fighter):
    def __init__(self,profile,rig):
        self.profile,self.rig,self.joints = profile,rig,profile['joints']
        self.rest = runtime_world_matrices(profile)
        self.point = [m.translation for m in self.rest]
        axis = Matrix(profile['authoring_to_runtime']).to_4x4()
        self.source = [axis @ rig.data.bones[j['name']].matrix_local for j in self.joints]
        self.inverse = [m.inverted() for m in self.source]
        self.identity = Matrix.Identity(4)

    def jab(self,guard,t,n,side):
        """Strike off a planted guard. Elbows stay outside the largest coat."""
        a = 4 if side==1 else 6
        b = 7 if side==1 else 10
        load = sin(pi*min(t/a,1))**2
        strike = ease((t-1)/(a-1))*ease((n-t)/(n-b))
        press = ease(t/(a+1))*ease((n-t)/(n-b))
        ref = self.world(guard)
        self.deform = {}
        self.deform[1] = ref[1]
        yaw = -.29+(.29-side*.59)*press+side*.13*load
        self.place(2,rot(Y,yaw)@rot(X,.30+.17*press))
        self.place(7,rot(Y,-.18)@rot(X,.14))
        self.place(8,rot(Y,-.32)@rot(X,.07))
        for j,s in [(4,1),(10,-1)]:
            hand = self.parent(j)@self.point[j]
            active = side==s
            reach = 149+(70*strike-39*load if active else -11*strike)
            rise = (-18-17*strike) if active else 3
            goal = hand+Vector((-s*(21+9*strike),rise,reach))
            self.solve(j,j+1,j+2,goal,Vector((s*.58,-1,-.1)),
                       rot(Y,-s*.12)@rot(X,-2.11+(.5*strike if active else 0)))
        result = self.basis()
        for key in guard:
            if key.startswith(('hip.','thigh.','shin.','ankle.','foot.')):
                result[key] = guard[key]
        return blend(guard,result,ease(t/2)*ease((n-t)/5))

    def kick(self,old,guard,t,n):
        """Keep the hands guarding the chest throughout the committed kick."""
        weight = ease(t/6)*ease((n-t)/9)
        original = self.world(old)
        self.deform = {j:original[j] for j in (1,2,7)}
        self.place(8,rot(Y,-.32)@rot(X,.12))
        for j,s in [(4,1),(10,-1)]:
            shoulder = self.parent(j)@self.point[j]
            self.solve(j,j+1,j+2,shoulder+Vector((-s*15,7,127+17*s)),
                       Vector((s*.78,-1,-.3)),rot(Y,-s*.22)@rot(X,-2.32))
        fixed = self.basis()
        changed = blend(old,fixed,weight)
        for key in changed:
            if key.startswith(('upper_arm.','forearm.','hand.','shoulder.','head')):
                old[key] = changed[key]
        return old


def revise(profile,lib,load,save,key_clip):
    rig = load(lib)
    scene = bpy.context.scene
    if scene.get('base_human_revision'):
        raise ValueError('Only apply the guard pass once')
    human = Human(profile,rig)
    guard = sample(rig,scene,bpy.data.actions['BASE_IDLE'],0)
    for slot in ('JAB_1','JAB_2','FTILT','FTILT_HIGH','FTILT_LOW','FALL','FALL_AERIAL'):
        old = bpy.data.actions['BASE_'+slot]
        n = int(old.frame_range[1])
        poses = []
        if slot.startswith('FALL'):
            # Sustain descent. Separate the feet, let the hands drift and keep the face level.
            start = sample(rig,scene,old,0)
            for t in range(43):
                u = 2*pi*t/42
                pose = {k:v.copy() for k,v in start.items()}
                for side,s in [('L',1),('R',-1)]:
                    for part,v in [('upper_arm',.15),('forearm',-.16),('thigh',.09),('shin',-.13)]:
                        key = part+'.'+side
                        pose[key] = pose[key]@Matrix.Rotation(s*v*sin(u),4,'Z')
                pose['head'] = pose['head']@Matrix.Rotation(.047*sin(2*u),4,'X')
                poses.append(pose)
        else:
            for t in range(n+1):
                if slot.startswith('JAB'):
                    poses.append(human.jab(guard,t,n,1 if slot=='JAB_1' else -1))
                else:
                    poses.append(human.kick(sample(rig,scene,old,t),guard,t,n))
        markers = {m.name:m.frame for m in old.pose_markers}
        bpy.data.actions.remove(old)
        action = key_clip(rig,'BASE_'+slot,poses)
        for key,frame in markers.items():
            action.pose_markers.new(key).frame = 42 if key=='END' and slot.startswith('FALL') else frame
    scene['base_human_revision'] = 2
    sample(rig,scene,bpy.data.actions['BASE_IDLE'],0)
    save(lib)


def plant(profile,lib,load,save,key_clip):
    """Load the support knee for the three forward kicks and settle the standing taunt."""
    from body import Model
    from seed import BASE
    import json
    person = json.loads((BASE/'people.json').read_bytes())['Core']
    shoes = {19:set(),24:set()}
    for joint,verts,_,_ in Model(person).faces:
        if joint in shoes:
            shoes[joint].update(tuple(round(v) for v in p) for p in verts)
    rig = load(lib)
    scene = bpy.context.scene
    assert scene['base_human_revision']==2
    human = Human(profile,rig)
    for slot in ('FTILT','FTILT_HIGH','FTILT_LOW','TAUNT'):
        old = bpy.data.actions['BASE_'+slot]
        poses = []
        for t in range(int(old.frame_range[1])+1):
            pose = sample(rig,scene,old,t)
            world = human.world(pose)
            floor = min(((world[j]@human.rest[j])@Vector(p)).y for j in shoes for p in shoes[j])
            shift = Vector((0,-floor-.5,0))
            pose['pelvis'].translation += human.inverse[1].to_3x3()@shift
            poses.append(pose)
        marks = {m.name:m.frame for m in old.pose_markers}
        bpy.data.actions.remove(old)
        action = key_clip(rig,'BASE_'+slot,poses)
        for k,v in marks.items():
            action.pose_markers.new(k).frame=v
    scene['base_human_revision'] = 3
    sample(rig,scene,bpy.data.actions['BASE_IDLE'],0)
    save(lib)
