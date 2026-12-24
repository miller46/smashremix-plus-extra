"""Decode the compiled movesets and project active joints into a side view.
Targets approximate two circular hurt regions. Not a live collision test.
"""
from review import *
from combat import times
from tests.blitz_mips import CompiledRom, symbols
lease()
folder=OUT/sys.argv[1]
file=next(folder.glob('*.z64'))
receipt=read(folder/'build.json')
assert receipt['sha256']==sha(file)
size=read(folder/'size.json')['DRAGONITE']['scale']
rom=CompiledRom(file)
L=symbols(folder/'logfile.log')
def windows(address):
    frame=0;active={};rows=[]
    for _ in range(120):
        inst=rom.word(address)
        op=inst>>26
        if not inst:
            assert not active
            return rows
        if op==1:
            for t in range(frame,frame+(inst&0xffff)):
                if active:rows.append((t,list(active.values())))
            frame+=inst&0xffff
        elif op==3:
            i=(inst>>23)&7;j=((inst>>13)&0x3ff)-4
            r,x,y,z=struct.unpack_from('>Hhhh',rom.data,rom.offset(address)+4)
            assert 0<=j<25 and i not in active and r>0
            # Native flag bits in the low halfword enable ground and air contact.
            assert (rom.word(address+12)&3)==3,hex(address)
            active[i]=(j,np.array([x,y,z,1]),r/2,(inst>>5)&255)
            address+=16
        elif op==6:active.clear()
        elif op==12:address+=4 # grab descriptor
        elif op==38:address+=12
        else:assert op in (14,20,22),hex(inst)
        address+=4
    raise AssertionError('missing end')
def inspect(s,src,cmd=None):
    w=decode(s)
    rows=windows(L['Dragonite'+src+'.'+(cmd or s.lower())])
    assert rows
    contacts={};positions=[];volumes={}
    for t,hits in rows:
        cur=[];volumes[t]=[]
        for j,v,r,dmg in hits:
            x,y,z=(w[t,j]@v)*size
            volumes[t].append([float(x),float(y),float(z),float(r)])
            cur.append((float(z),float(y),float(r),int(dmg)))
        positions.append((t,cur))
    for name,heights,radius in [('small',(91,192),95),('tall',(150,425),153)]:
        contacts[name]=[]
        for dist in range(-1300,3201,50):
            if any((z-dist)**2+(y-h)**2 <= (r+radius)**2 for _,boxes in positions for z,y,r,_ in boxes for h in heights):
                contacts[name].append(dist)
    ticks=[t for t,_ in positions]
    key=s.split('_')[0] if s.startswith(('FTILT','FSMASH')) else s
    if key in times:
        a,b=times[key][:2]
        assert ticks==list(range(a,b))+(list(range(31,37)) if s=='DSMASH' else []),s
    print(s, len(ticks),[(min(v),max(v)) if v else None for v in contacts.values()])
    return dict(active=ticks,hits=positions,targets=contacts,volumes=volumes)
report={'GRAB':inspect('GRAB','GrabsData')}
for name in read(PKG/'animation_sources.json')['bindings']:
    key=name.split('_')[0] if name.startswith(('FTILT','FSMASH')) else name
    if key in times:
        scope='DashData' if key=='DASH_ATTACK' else 'AttacksData' if 'TILT' in key or 'JAB' in key else 'CombatData'
        report[name]=inspect(name,scope)
for action in ('GROUND','AIR'):
    report['BEAM_'+action]=inspect('BEAM_'+action,'Beam','burst')
    report['RAGE_'+action]=inspect('RAGE_'+action,'Specials','fire_moveset')
    report['USP_'+action]=inspect('USP_'+action,'RecoveryData')
for name in ('GRAB','USMASH','UTILT','RAGE_GROUND','BEAM_GROUND','JAB_1','DTILT','DASH_ATTACK','FSMASH'):
    assert 350 in report[name]['targets']['small'],name
assert 2400 in report['BEAM_GROUND']['targets']['tall']
assert -400 in report['BAIR']['targets']['tall']
assert -600 in report['DSMASH']['targets']['tall']
# Check actual tip coverage. A center outside the mesh would incorrectly
# reward a disjointed hit when the tail curves toward the camera.
tris=read(OUT/'model.json')['packed_triangles']
vertices=np.array([v+[1] for tri in tris if tri['joint']==15 for v in tri['vertices']])
world=decode('DSMASH')
rear=[]
for t,hits in report['DSMASH']['hits']:
    if t<31:continue
    ring=(vertices@world[t,15].T)*size
    _,y,z=ring[ring[:,2].argmin()]
    assert any((hx-z)**2+(hy-y)**2<=r**2 for hx,hy,r,_ in hits[:3]),(t,z,y)
    rear.append(float(z))
assert len(rear)==6 and min(rear)<-500 and all(z<0 for z in rear)
print('Rear tip inside tail hitboxes on all six active ticks',np.round(rear))
for name in ('AIR_JUMP_F','AIR_JUMP_B'):
    w=decode(name)
    for j in (3,9):
        tip=w[:,j]@np.r_[np.array([0,105,-300])@R[j],1]
        assert np.ptp(tip[:,1])>200
# Inspect the belly's actual geometry during the active falling frames.
belly=np.array([v+[1] for tri in tris if tri['joint']==2 for v in tri['vertices']])
for name in ('USP_AIR','USP_GROUND'):
    world=decode(name)
    for t,hits in report[name]['hits']:
        if t<20:continue
        pts=(belly@world[t,2].T)*size
        _,y,z=pts[pts[:,1].argmin()]
        assert any((hx-z)**2+(hy-y)**2<=r**2 for hx,hy,r,_ in hits),t
        assert world[t,8,2,3]-world[t,2,2,3]>360,t
landing=decode('LANDING_SPECIAL')
for j in (2,19,24):
    points=np.array([v+[1] for tri in tris if tri['joint']==j for v in tri['vertices']])
    heights=landing[:,j,1,:]@points.T
    assert heights.min()>=-3 and heights.min()<9,(j,heights.min())
for name in ('DAIR','RUN','RAGE_GROUND','AIR_JUMP_F','USP_GROUND','LANDING_SPECIAL'):
    w=decode(name)
    for j in (16,21):
        ankle=w[:,j]@np.r_[(xyz[j+3]-xyz[j])@R[j],1]
        gap=np.linalg.norm(w[:,j+3,:,3]-ankle,axis=1)
        assert max(gap)<3,(name,max(gap))
write(folder/'contact.json',dict(sha256=receipt['sha256'],routes=report,scope='Scaled attack positions and side-view target approximations, no stage travel or victim collision response.'))
print(len(report),'attack routes and',sum(len(k['active']) for k in report.values()),'active ticks checked')
