"""Analytical two-link IK on the saved Mises armature, in native model units."""
from math import sqrt, exp
from mathutils import Matrix,Vector as V
from scripts.blitz_humanoid.rig import runtime_world_matrices
from scripts.blitz_humanoid.export_animation import _curves
import bpy

def R(x=0,y=0,z=0):return Matrix.Rotation(z,3,'Z')@Matrix.Rotation(y,3,'Y')@Matrix.Rotation(x,3,'X')

class Skeleton:
    def __init__(self,rig,profile):
        self.rig=rig
        self.joints=profile['joints']
        self.anchors=[m.translation for m in runtime_world_matrices(profile)]
        c=Matrix(profile['authoring_to_runtime']).to_4x4()
        self.bases=[c@rig.data.bones[j['name']].matrix_local for j in self.joints]
        self.soles={19:[],24:[]}
        for ob in bpy.context.scene.objects:
            if ob.type!='MESH':continue
            for v in ob.data.vertices:
                name=ob.vertex_groups[v.groups[0].group].name
                if name.startswith('foot.'):
                    j=19 if name.endswith('L') else 24
                    self.soles[j].append(c@v.co-self.anchors[j])
    def parent(self,j):
        k=self.joints[j]['parent']
        while k!=None and k not in self.world:k=self.joints[k]['parent']
        return self.world.get(k,Matrix.Identity(4))
    def place(self,j,r,target=None):
        p=self.anchors[j];w=r.to_4x4()
        w.translation=(self.parent(j)@p if target is None else target)-r@p
        self.world[j]=w
    def ik(self,j,end,target,pole,rot):
        a,b,c=(self.anchors[i] for i in (j,j+1,end))
        p=self.parent(j)@a
        v=target-p
        L,M=(a-b).length,(b-c).length
        axis=v.normalized()
        length=max(abs(L-M)+.5,min(L+M-1,v.length))
        if j in (4,10) and v.length>L+M-13:length=L+M-1-12*exp(-(v.length-L-M+13)/12)
        guide=(pole-axis*pole.dot(axis)).normalized()
        f=(L*L-M*M+length*length)/(2*length)
        u=f*axis+sqrt(max(0,L*L-f*f))*guide
        self.place(j,(b-a).rotation_difference(u).to_matrix())
        self.place(j+1,(c-b).rotation_difference(axis*length-u).to_matrix())
        self.place(end,rot)
    def solve(self,p):
        x,y,z,yaw=p['hip'];self.world={}
        legs=[]
        for j,sign,k in [(19,1,'l'),(24,-1,'r')]:
            w,h,d,angle,turn=p[k]
            foot=R(angle,turn)
            target=V((w,h+.35-min((foot@v).y for v in self.soles[j]),d))
            h0=R(0,yaw)@(self.anchors[j-3]-self.anchors[1])
            if h<.1:y=min(y,target.y-h0.y+sqrt(max(0,348**2-(x+h0.x-w)**2-(z+h0.z-d)**2)))
            legs.append((j-3,j,target,V((sign*.42,min(h/215,1),1)),foot))
        self.place(1,R(0,yaw),V((x,y,z)))
        for leg in legs:self.ik(*leg)
        self.place(2,R(*p['body']))
        pitch,look=p['eyes']
        self.place(7,R(.6*pitch,.5*look))
        self.place(8,R(pitch,look,p['body'][2]*.52))
        for j,side,key in [(4,1,'a'),(10,-1,'b')]:
            dx,dy,dz,ang,*aim=p[key]
            wrist=self.parent(j)@self.anchors[j]+V((dx,dy,dz))
            self.ik(j,j+2,wrist,V((side*.87,-1,-.62)),R(ang,aim[0] if aim else -.06))
        return self.world
    def bake(self,k,frames):
        rig=self.rig;rig.animation_data.action=None
        seq=[self.solve(p) for p in frames]
        if k=='DSMASH':
            from impact import sweep_angle
            for t,world in enumerate(seq):
                turn=R(0,sweep_angle(t)).to_4x4()
                for j in world:world[j]=turn@world[j]
        if k in ('RUN_TURN','TURN'):
            for t,world in enumerate(seq):
                u=min(1,max(0,(t-4)/16 if k=='RUN_TURN' else t/9))
                turn=R(0,-3.14159265*u*u*(3-2*u)).to_4x4()
                for j in world:world[j]=turn@world[j]
        # Transport elbow roll around vertical rather than letting a sleeve flip.
        for j in (5,11):
            seg=self.anchors[j+1]-self.anchors[j]
            axes=[(p[j].to_3x3()@seg).normalized() for p in seq]
            spins=[seq[0][j].to_3x3()]
            for a,b in zip(axes,axes[1:]):spins.append(a.rotation_difference(b).to_matrix()@spins[-1])
            q=(seq[-1][j].to_3x3()@spins[-1].transposed()).to_quaternion()
            angle=q.angle*(1 if q.axis.dot(axes[-1])>=0 else -1)
            for t in range(1,len(seq)-1):
                self.world=seq[t];s=t/(len(seq)-1)
                self.place(j,Matrix.Rotation(angle*s*s*(3-2*s),3,axes[t])@spins[t])
        act=bpy.data.actions.new('SEMINAR_'+k);act.use_fake_user=True
        rig.animation_data.action=act
        values={}
        for j in seq[0]:
            name=self.joints[j]['name'];bone=rig.pose.bones[name]
            bone.rotation_mode='XYZ'
            rot=[];pos=[]
            for self.world in seq:
                B=self.bases[j]
                m=B.inverted()@self.parent(j).inverted()@self.world[j]@B
                rot.append(m.to_euler('XYZ',rot[-1]) if rot else m.to_euler('XYZ'))
                pos.append(m.translation)
            for prop,v in [('rotation_euler',rot)]+([('location',pos)] if j==1 else []):
                bone.keyframe_insert(prop,frame=0,group=name)
                values[bone.path_from_id(prop)]=v
        for f in _curves(act):
            pts=f.keyframe_points;pts.add(len(seq)-1)
            pts.foreach_set('co',[a for t,v in enumerate(values[f.data_path]) for a in (t,v[f.array_index])])
            for q in pts:q.interpolation='LINEAR'
            f.update()
        rig.animation_data.action=None
        return act
