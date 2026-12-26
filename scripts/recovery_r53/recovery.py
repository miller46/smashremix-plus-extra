"""Compare launch options with the installed jumps, gravity, drift and ledge windows.

Jump checks enter the game's common aerial jump check. Special checks exercise
the launch callbacks separately, then sample motion through positive velocity.
The arc probe has no map, opponents or animation loader.
"""
from build import ROOT, D, C, BASE, A, b, read, write, digest, ROM
from tests.test_css_preview_runtime import CssRom
from tests.blitz_mips import Mips, CompiledRom, symbols
from tests.css_native_files import compiled_file_table
from pathlib import Path
import math
import struct
import sys

O,F,H,P=0x81000000,0x81001000,0x81003000,0x81004000
LAUNCH = dict(Achilles='AchillesRecovery',Blitz='BlitzUSP',Boris='BorisUSP',
              CuChulainn='CuSpecials',DrMundo='DrMundoRecovery',
              Dragonite='DragoniteRecovery',Gyarados='GyaradosRecovery',
              Kamek='KamekRecovery',Mises='MisesSpecial',Rodman='RodmanBasketball',
              Scorpion='Scorpion.ScorpionSpecial',Skellington='SkellingtonUSP',
              SubZero='SubZeroSpecials',Zangief='ZangiefSky')
FOCUS=('Achilles','Blitz','Kamek','Mises','Scorpion')
EXTRA={'Bomberman':0xe2,'Kazuya':0xf7,'DKUlt':0xe7,'Rebecca':0xe3,
       **dict.fromkeys(['Knuckles','MKnuckles','CBKnuckles','CBMKnuckles'],0xe4),
       **dict.fromkeys(['MRGAW','MRGAWPLUS','MRGAWTHREED'],0xe1)}
ROOT_MOTION={'Core':(0xee,), 'Stout':(0xee,), 'Tall':(0xee,), 'Cloud':(0xee,),
             'Ken':(0xf4,), 'Ryu':(0xf4,), 'Terry':(0xf4,0xf5), 'Clippy':(0xe2,),
             'MetaKnight':(0xde,)}


class Image(CssRom):
    def offset(self,a):
        if 0x8013D930<=a<0x80190000:
            return CompiledRom.offset(a)
        return super().offset(a)


class Roster:
    def __init__(self,path):
        self.root=path
        folder=path/'candidate'
        info=read(folder/'build.json')
        self.sha=info['rom_sha256']
        self.ids=info['packages']
        self.L=symbols(folder/'symbols.log')
        self.im=Image(folder/ROM)
        self.files=compiled_file_table(self.im)

    def select(self,n):
        self.n=n
        self.kind=int(self.ids[n.upper()],16)
        a=self.im.word(0x80116e10+4*self.kind)
        assert a==self.L['Character.'+n.upper()+'_character_struct']
        self.base=a
        offset=self.im.word(a+0x60)
        data=bytes(self.files[self.im.word(a)].extract('data'))
        self.attrs=data[offset:offset+0x348]
        self.jumps=struct.unpack_from('>I',self.attrs,0x64)[0]
        self.usp=self.im.word(self.L['Character.air_usp.table']+4*self.kind)
        assert self.usp and 2<=self.jumps<=6

    def value(self,offset):
        return round(struct.unpack_from('>f',self.attrs,offset)[0],4)

    def actor(self,face=1,x=0,y=80):
        q=Mips(self.im)
        q.map(O,bytes(0x10000))
        for a,v in [(O+0x84,F),(O+0x74,H),(F+4,O),(F+8,self.kind),(F+0x44,face&0xffffffff),
                    (F+0x9c8,P),(F+0x14c,1),(F+0x24,26),(F+0x8e8,H)]:
            q.write(a,v)
        for i in range(0,0xc0,4):
            q.write(P+i,struct.unpack_from('>I',self.attrs,i)[0])
        q.write(F+0x148,1,1)
        q.write(F+0x1c2,x&255,1)
        q.write(F+0x1c3,y&255,1)
        q.traps[0x800E6F24]=lambda c:c.write(F+0x24,c.r[5])
        q.traps[0x800DEEC8]=lambda c:c.write(F+0x14c,1)
        q.traps[0x800E0830]=lambda c:None
        q.traps[0x801438F0]=lambda c:c.write(F+0x24,0x39)
        for key in ['SkellingtonUSP.flame_','BlitzUSP.launch_effect_','BlitzUSP.catch_effect_',
                    'MundoPulse.emit_','SubZeroIce.burst_','RodmanBasketball.fire_']:
            q.traps[self.L[key]]=lambda c:None
        q.map(self.L['Scorpion.ScorpionFlame.epochs'],bytes(16))
        return q

    def jump(self):
        q=self.actor(x=60)
        for a in [0x800F3794,0x8013FA90,self.L['FootStool.foot_stool_check_']]:
            q.traps[a]=lambda cpu:cpu.r.__setitem__(2,0)
        q.run(0x8014019c,a0=O,limit=30000)
        return dict(action=hex(q.read(F+0x24)),used=q.read(F+0x148,1),
                    x=round(q.float_at(F+0x48),3),y=round(q.float_at(F+0x4c),3))

    def special(self,face,stick):
        n=self.n
        q=self.actor(face,stick*face)
        s=LAUNCH[n]+'.'
        q.write(F+0x24,0xee)
        q.write(F+0x17c,1)
        if n in ('Kamek','DrMundo','Gyarados','Dragonite'):
            q.write(F+0x188,0x4d520003)
            q.write(F+0xa0c,self.L[s+'cleanup_'])
        if n=='SubZero':
            q.write(F+0x184,0x535a5350)
            q.write(F+0x188,0xee)
            q.write(F+0xa0c,self.L[s+'cleanup_'])
        if n=='Skellington':
            q.write(F+0x184,1)
        q.run(self.L[s+'launch_'],a0=O)
        x,y=q.float_at(F+0x48),q.float_at(F+0x4c)
        assert y>0,(n,x,y)
        if n=='Scorpion':
            assert q.read(F+0xb20)==1
            for t in range(12):
                q.run(self.L[s+'physics_'],a0=O)
                assert (q.float_at(F+0x48),q.float_at(F+0x4c))==(x,y)
        return [round(face*x,3),round(y,3)]

    def arc(self,stick,drop,up=80):
        q=self.actor(x=stick,y=up)
        q.float_at(F+0x4c,drop)
        q.r[5]=F
        q.run(self.usp,a0=O)
        status=q.read(F+0x24)
        assert status==EXTRA.get(self.n,0xee)
        row=self.L['Character.'+self.n.upper()+'_action_array']+20*(status-220)
        main,physics=(self.im.word(row+i) for i in (4,12))
        # Replay the event setting the relevant movement flag. Check that
        # event and its timing against the assembled command stream.
        flags={}
        if self.n in EXTRA:
            mot=self.im.word(row)>>22
            cmd=self.im.word(self.im.word(self.base+0x64)+12*mot+4)
            if 'Knuckles' in self.n:
                assert self.im.block(cmd+36,8)==bytes.fromhex('08000005 54000001')
                q.write(F+0x184,0x81005000)  # inert spring object
                flags={5:(0x17c,1)}
            if self.n=='Bomberman':
                assert self.im.block(cmd+8,8)==bytes.fromhex('04000008 54000001')
                flags={8:(0x17c,1)}
            if self.n.startswith('MRGAW'):
                off=108 if self.n=='MRGAWTHREED' else 84
                assert self.im.word(cmd+off)==0x5c000002
                assert any(self.im.word(cmd+off-d)==0x08000006 for d in (12,16,20))
                flags={6:(0x184,2),10:(0x184,3)}
            if self.n=='Rebecca':
                assert self.im.block(cmd+28,12)==bytes.fromhex('08000011 58000002 04000001')
                assert self.im.word(cmd+48)==0x5c000002 and self.im.word(cmd+144)==0x5c000004
                # Only trace the directed burst. The status transition at
                # its end needs the full character model and second action.
                flags={18:(0x184,2)}
                main=0
        points=[]
        x=y=0.
        launch=0
        cap={'DKUlt':70,'Rebecca':22}.get(self.n,63)
        for t in range(1,cap+1):
            q.float_at(O+0x78,t)
            if t in flags:
                offset,value=flags[t]
                q.write(F+offset,value)
            if main:q.run(main,a0=O)
            if q.read(F+0x24)==0x39:
                assert self.n=='Kamek' and t==40
                break
            assert q.read(F+0x24)==status
            q.run(physics,a0=O)
            vx,vy=q.float_at(F+0x48),q.float_at(F+0x4c)
            if launch and vy<=0:
                break
            if not launch and vy>0:
                launch=t
            x+=vx
            y+=vy
            points.append([round(x,2),round(y,2)])
        assert launch and (t<cap or self.n in ('DKUlt','Rebecca')),(self.n,launch,t)
        return dict(launch=launch,ticks=len(points),peak=points[-1],capped=len(points)==cap,
                    low=min(0,min(p[1] for p in points)))

    def root_motion(self,status):
        # Read the track from the actual special's action and motion tables.
        # This is the source movement before special-specific multipliers.
        sys.path.insert(0,str(ROOT/'scripts/ssb64_model'))
        import figatree, jointanim
        row=self.L['Character.'+self.n.upper()+'_action_array']+20*(status-220)
        motion=self.im.word(row)>>22
        fid=self.im.word(self.im.word(self.base+0x64)+12*motion)
        d=bytes(self.files[fid].extract('data'))
        nodes,links=figatree.pointer_array(d,figatree.first_pointer_head(d))
        track=figatree.play(d,links,nodes[0],dict.fromkeys(jointanim.EDITABLE,0),max_frames=96)
        def span(v):return round(max(v)-min(v),1)
        return dict(file=fid,frames=track['frames'],y=span(track['samples']['ty']),z=span(track['samples']['tz']))

    def hang(self):
        q=self.actor(x=60)
        row=self.L['Character.SNAKE_action_array']+20*(0x119-220)
        assert self.im.word(row+4)==self.L['SnakeSpecial.Cypher.Hang.main']
        q.write(F+0x24,0x119)
        q.write(F+0x17c,0x81005000)
        q.write(F+0x30,999)
        velocities=[]
        for t in range(1,21):
            q.float_at(O+0x78,t)
            q.run(self.im.word(row+4),a0=O)
            q.run(self.im.word(row+12),a0=O)
            velocities.append(round(q.float_at(F+0x4c),2))
        return velocities

    def survey(self):
        label=next((k for k,v in self.L.items() if v==self.usp),hex(self.usp))
        row=dict(id=hex(self.kind),up=label,jumps=self.jumps-1,airSpeed=self.value(0x50),
                 gravity=self.value(0x58),ledge=[self.value(i) for i in (0xac,0xb0)])
        row['jump']=self.jump()
        row['jumpRise']=rise(row['jump']['y'],row['gravity'])
        if self.n in LAUNCH:
            for stick in (0,80,-80):
                a=self.special(1,stick)
                assert a==self.special(-1,stick)
                row[str(stick)]=a
        if self.n in LAUNCH or self.n in EXTRA:
            row['still']=self.arc(0,0)
            row['vertical']=self.arc(0,-30)
            row['diagonal']=self.arc(55,-30,55)
            row['late']=self.arc(60,-30)
        if self.n in ROOT_MOTION:
            row['root']=[self.root_motion(st) for st in ROOT_MOTION[self.n]]
        if self.n=='Snake':
            row['hang']=self.hang()
        return row


def rise(y,g):
    # Pure vertical impulse proxy, subtracting the fighter's gravity once per
    # tick. Excludes startup loss, stalls, fast falling, walls and ledge snap.
    return round(sum(max(0,y-t*g) for t in range(1,math.ceil(y/g))))


def main():
    b.lease()
    report={}
    for version,base,names in [('R52',BASE,FOCUS),('R53',D,sorted(read(C/'sources.json'))),
                               ('C01',A/'clippy-c01',['Clippy'])]:
        roster=Roster(base)
        assert roster.sha==digest(base/'candidate'/ROM)
        data=report[version]=dict(rom=roster.sha,roster={})
        for n in names:
            roster.select(n)
            row=data['roster'][n]=roster.survey()
            print(version,n,row,flush=True)
    assert len(report['R53']['roster'])==35
    for n in FOCUS:
        old,new=[report[k]['roster'][n] for k in ['R52','R53']]
        for aim in ('0','80','-80'):
            assert old[aim][1]<new[aim][1] and abs(old[aim][0])<=abs(new[aim][0])
        assert new['jump']==old['jump']
        for route in ['vertical','diagonal','late','still']:
            assert new[route]['peak'][1]>old[route]['peak'][1],(n,route)
    write(C/'recovery-screen.json',report)


if __name__=='__main__':main()
