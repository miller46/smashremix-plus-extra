"""Inspect both bodies through contact using the installed native attachment math."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from scripts.zangief.cyclone.audit import D, ROOT, BASE, CssRom, compiled_file_table, symbols, throws
from scripts.zangief.cyclone.review import geometry,frames
from scripts.base_human import paired_view, review as raster
from scripts.base_human.throws import grab
from unittest.mock import patch
import numpy as np
import json,os,struct,base64
from PIL import Image,ImageDraw,ImageFont

def setup(v,rom):
    out=D/v
    folder=D/rom
    path=folder/json.loads((folder/'build.json').read_bytes())['rom']
    labels=symbols(folder/'logfile.log')
    table=compiled_file_table(CssRom(path))
    profile=json.loads((BASE/'profile.json').read_bytes())
    with patch.object(throws,'attach',lambda case,_:[case]):
        case,=throws.test_release(path,labels,table,{'Zangief':{}},profile,paired=True)
    add_hold(case)
    if v==rom:return case
    # Preflight only. Substitute candidate exports into the prior callback image.
    for k in case.tracks:
        raw=(out/'Zangief/animations'/(k+'.bin')).read_bytes()
        case.tracks[k]=grab.decode_tracks(raw,26)
    return case

def add_hold(case):
    ta=case.labels['Character.ZANGIEF_action_array']
    ix=next(i for i in range(64) if case.rom.word(ta+i*20+4)==case.labels['ZangiefSPD.hold_main_'])
    case.hold=0xdc+ix
    row=case.rom.word(case.struct+0x64)+12*(case.rom.word(ta+ix*20)>>22)
    raw=bytes(case.table[case.rom.word(row)].extract('data'))
    case.tracks['SPD_HOLD']=grab.decode_tracks(raw,26)

def simulate(case,slot,count,size=1.,facing=1,metrics=None):
    pull=slot=='GRAB_PULL'
    slam=slot=='SPD_HOLD'
    status=0xab if pull else 0xba
    root,body=paired_view.partner(case,'Zangief',status,count)
    c=case.fixture(facing=facing)
    # atan2 coefficients from the resident block loaded at 80000400.
    c.map(0x8003e300,case.rom.data[0x3ef00:0x3f000])
    case.capture_victim(c)
    c.write(grab.VFP+0x24,status)
    if not pull:c.write(grab.FP+0x24,169 if slot=='THROW_F' else 170)
    if slam:
        c.write(grab.FP+0x24,case.hold)
        c.write(grab.VFP+0x9e0,case.labels['ZangiefSPD.victim_physics_'])
        c.write(grab.VFP+0x17c,grab.O)
        c.write(grab.VFP+0x180,grab.FP)
        def source(cpu):
            assert cpu.r[5]==grab.HAND
            w=case.actor_world(c,12)
            w[:3,:3]/=np.linalg.norm(w[:3,:3],axis=0)[None,:]
            for r in range(4):
                for col in range(4):cpu.float_at(cpu.r[4]+(col*4+r)*4,float(w[r,col]))
        c.traps[0x800C9A38]=source
    result=[];errors=[];angles=[]
    for t in range(count):
        case.set_pose(c,slot,t)
        for k in range(3):
            c.float_at(grab.VTOP+0x40+4*k,size)
            c.float_at(grab.CHILD+0x1c+4*k,float(root[t,k,3]))
        c.run(case.labels['ZangiefSPD.victim_physics_'] if slam else case.label('victim_physics_'),a0=grab.V)
        assert c.read(grab.FP+0x95c)==grab.HEAVY
        def top(addr):
            return grab.matrix([c.float_at(addr+off+4*i) for off in (0x30,0x1c,0x40) for i in range(3)])
        me=top(grab.TOP)
        own=me@np.array(grab.worlds(case.tracks[slot],t,case.profile)[:25])
        held=top(grab.VTOP)
        delta=(held@root[t]-own[12])[:3,3]
        assert np.linalg.norm(delta[[0,2]] if pull else delta)<.02,(slot,t,delta)
        errors.append(float(np.linalg.norm(delta[[0,2]] if pull else delta)))
        want=case.actor_world(c,12 if slam else 25)[:3,:3]
        want/=np.linalg.norm(want,axis=0)[None,:]
        angles.append(float(np.max(abs(want-held[:3,:3]/size))))
        mats=np.concatenate([own,held@body[t]])[:,:3]
        mats[:,:,3]-=me[:3,3]
        result.append(mats)
    if metrics is not None:
        metrics.update(worst_error=max(errors),rotation_error=max(angles))
        assert max(angles)<.003,(slot,size,facing,angles)
    return np.array(result)

def verify(case,sizes):
    checks=[]
    add_hold(case)
    for name,size in sizes.items():
        for facing in [-1,1]:
            for slot,n in [('GRAB_PULL',15),('THROW_F',17),('THROW_B',19),('SPD_HOLD',65)]:
                rec=dict(fighter='Zangief',target_scale=name,slot=slot,facing=facing,ticks=n)
                simulate(case,slot,n,size['scale'],facing,rec)
                checks.append(rec)
    return checks

def vertices(data,geo):
    v=np.frombuffer(base64.b64decode(geo['verts']),'<f4').reshape(-1,4).copy()
    j=v[:,0].astype(int)
    v[:,0]=1
    return np.einsum('tnij,nj->tni',data[:,j],v[:,[1,2,3,0]])

def board(pics,n):
    w,h=pics[0].size
    im=Image.new('RGB',(w*n,h*((len(pics)+n-1)//n)))
    for i,p in enumerate(pics):im.paste(p,(i%n*w,i//n*h))
    return im

def flat_jump(case):
    gravity,terminal=struct.unpack_from('>ff',case.main,case.attrs+0x58)
    def value(k):return struct.unpack('>f',case.rom.block(case.labels['ZangiefMovesData.'+k],4))[0]
    lift,drop=struct.unpack('>f',case.rom.block(case.labels['ZangiefMovesData.spd_lift']+4,4))[0],value('spd_drop')
    print('Jump',gravity,terminal,lift,drop)
    height=velocity=0
    arc=[]
    for t in range(64):
        if t==6:velocity=lift
        if t==24:velocity=drop
        if t>=6:
            velocity=max(-terminal,velocity-gravity)
            height=max(0,height+velocity)
        arc.append(height)
        if t>=24 and not height:break
    assert len(arc)<64
    return np.array(arc)

def study(v,rom):
    assert os.environ.get('BLITZ_HEAVY_LOCK_HELD')=='1'
    case=setup(v,rom)
    out=D/v
    first=geometry(out/'Zangief')
    second=raster.mesh(ROOT/'artifacts/base-human','Tall')[0]
    arc=flat_jump(case)
    data={}
    for k,n in [('GRAB_PULL',15),('THROW_F',17),('THROW_B',19),('SPD_HOLD',max(len(arc),37))]:
        a=simulate(case,k,n)
        data[k]=a
        feet=vertices(a[:,25:],second)[:,:,1].min(1)
        print(k,'R.hand XYZ / P2 head, hips, feet / floor')
        for t in range(n):
            print(t,*(a[t,j,:,3].round().astype(int) for j in (12,33,26,44)),round(feet[t]))
    data['FAIR']=frames(out/'Zangief','FAIR')*1.08
    np.savez(out/'pair.npz',arc=arc,**data)
    print('Planar motion',len(arc)-1,'height',max(arc))
    shots=[];actors=[];labels=[]
    for i,(k,times) in enumerate([('GRAB_PULL',[0,5,10,14]),('THROW_F',[4,8,11,16]),('THROW_B',[6,10,14,18]),('SPD_HOLD',[0,4,7,10,13,16,19,22,25,28,31,36]),('FAIR',[4,9,14,20,23,26,29,32])]):
        if k=='FAIR':
            actors.append(dict(mesh=first,clips=dict(pair=dict(world=raster.floats(data[k]),n=len(data[k])))))
        else:actors.append(paired_view.combined(first,second,data[k]))
        for t in times:
            shots.append((i,'pair',t if k=='FAIR' else 2*t,-90 if k=='FAIR' else 0))
            labels.append(k+' '+str(t))
    pics=raster.render(dict(actors=actors,width=258,height=246,scale=.167,ground=226),shots)
    for p,label in zip(pics,labels):ImageDraw.Draw(p).text((5,5),label,fill='white',font=ImageFont.truetype('arialbd.ttf',13))
    board(pics,4).save(out/'pairs.png')
    # Depth check and a complete return to guard after each heavy finish.
    shots=[(i,'pair',t if i==4 else 2*t, -55 if i==4 else 35)
           for i,times in [(1,[2,7,10,13,16]),(2,[2,8,12,16,18]),(3,[3,8,15,22,33]),(4,[6,9,15,20,24])]
           for t in times]
    board(raster.render(dict(actors=actors,width=222,height=207,scale=.15,ground=194,studio=False),shots),5).save(out/'grip-angle.png')
    order=[('THROW_F',[16,20,23,26,31,36]),('THROW_B',[18,21,25,28,31,36]),
           ('SPD_RECOVERY',[0,2,6,9,14,20]),('LANDING_FAIR',[0,2,4,6,9,14])]
    actor=dict(mesh=first,clips={})
    shots=[]
    for k,ts in order:
        w=frames(out/'Zangief',k)
        actor['clips'][k]=dict(world=raster.floats(w),n=len(w))
        shots.extend((0,k,t,-90) for t in ts)
    board(raster.render(dict(actors=[actor],width=184,height=188,scale=.198,ground=171,studio=False),shots),6).save(out/'release.png')
    report={}
    for j,h,label in [(4,10,'shoulders'),(16,21,'hips'),(19,24,'boots')]:
        pts=data['FAIR'][9:21]
        axis=pts[:,j,:,3]-pts[:,h,:,3]
        angle=np.degrees(np.arccos(np.clip(abs(axis[:,1])/np.linalg.norm(axis,axis=1),0,1)))
        report[label]=dict(max_degrees_from_vertical=float(angle.max()),min_separation=float(abs(axis[:,1]).min()))
        print(label,report[label])
    for k in ['THROW_F','THROW_B','SPD_HOLD']:
        a=data[k]
        low=vertices(a[:,25:],second)[:,:,1].min(1)
        if k=='SPD_HOLD':low=low[:len(arc)]+arc
        report[k]=dict(ticks=len(low),lowest=float(low.min()),end=float(low[-1]))
    (out/'pair-checks.json').write_text(json.dumps(report,indent=2))
    if rom!=v:
        from scripts.zangief.cyclone.motion import run
        from scripts.zangief.cyclone.floor import probe
        run(v)
        probe(v,['THROW_F','THROW_B','SPD_HOLD','SPD_RECOVERY','DTILT','DSMASH','LANDING_FAIR'])

if __name__=='__main__':study(sys.argv[1],sys.argv[-1])
