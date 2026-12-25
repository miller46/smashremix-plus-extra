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
size=read(folder/'size.json')['GYARADOS']['scale']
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
    rows=windows(L['Gyarados'+src+'.'+(cmd or s.lower())])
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
write(folder/'contact.json',dict(sha256=receipt['sha256'],routes=report,scope='Scaled attack positions and side-view target approximations, no stage travel or victim collision response.'))
for name in ('GRAB','USMASH','UTILT','RAGE_GROUND','BEAM_GROUND','JAB_1','DTILT','DASH_ATTACK','FSMASH'):
    assert 350 in report[name]['targets']['small'],name
assert -400 in report['BAIR']['targets']['tall']
assert -600 in report['DSMASH']['targets']['tall']
assert report['BEAM_GROUND']['active']==[*range(11,16),*range(19,24),*range(27,32)]
assert report['USP_GROUND']['active']==list(range(7,23))
# The fan follows the final spine ring. Use the packed tip, including lateral swing.
tris=read(OUT/'model.json')['packed_triangles']
for name in ('DSMASH','BAIR','DTILT'):
    vertices=np.array([v+[1] for tri in tris if tri['joint']==24 for v in tri['vertices']])
    w=decode(name)
    for t,hits in report[name]['volumes'].items():
        if name=='DSMASH' and t<31:continue
        pts=(vertices@w[t,24].T)*size
        fan=pts[vertices[:,1]>250]
        assert len(np.unique(fan,axis=0))==3
        for point in fan:
            gap=min(np.linalg.norm(point-h[:3])-h[-1] for h in hits[:2])
            assert gap<0,(name,t,point,gap)
for name in ('AIR_JUMP_F','AIR_JUMP_B'):
    w=decode(name)
    assert np.ptp(w[:,8,1,3])>55,(name,'head travel',np.ptp(w[:,8,1,3]))
    assert np.ptp(w[:,24,0,3])>60
for name in ('RAGE_GROUND','RAGE_AIR','GRAB','GRAB_PULL','THROW_B','THROW_F'):
    w=decode(name)
    lips=w[:,8]@np.r_[(tip-xyz[8])@R[8],1]
    assert np.max(np.linalg.norm(w[:,6,:,3]-lips,axis=1))<5
baseline=read(OUT/'G4/contact.json')['routes']
gains={}
for s,row in report.items():
    before=baseline[s]['hits']
    assert len(before)==len(row['hits'])
    changes=[]
    for (tick,boxes),(tick0,previous) in zip(row['hits'],before):
        assert tick==tick0-(4 if s.startswith('RAGE') else 0)
        for i,old in enumerate(previous):
            assert boxes[i][3]==old[3]
            changes.append(boxes[i][2]/old[2])
    assert min(changes)>1.35
    gains[s]=[min(changes),max(changes)]
write(folder/'radii.json',dict(sha256=receipt['sha256'],radius_ratios_vs_G4=gains))
print(len(report),'attack routes and',sum(len(k['active']) for k in report.values()),'active ticks checked')
