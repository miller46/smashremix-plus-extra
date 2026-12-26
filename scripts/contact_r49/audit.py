from pathlib import Path
import sys,json,os,hashlib
root=Path.cwd()
sys.path[:0]=[str(root),str(root/'scripts'),str(root/'tests')]
d=root/'artifacts/contact-r49'
base=root/'artifacts/landing-r48/candidate'
rom=d/sys.argv[1]/'candidate' if len(sys.argv)>1 else base
assert os.environ.get('BLITZ_HEAVY_LOCK_HELD')=='1'
def save(n,x): (d/(n+'.json')).write_text(json.dumps(x,indent=2))
import struct
from tests.test_css_preview_runtime import CssRom
from tests.css_native_files import compiled_file_table
rb=json.loads((rom/'build.json').read_bytes())
r=CssRom(rom/'ssb64asm_extra.z64')
assert hashlib.sha256(r.data).hexdigest()==rb['rom_sha256']
ids={k:int(v,16) for k,v in rb['packages'].items()}
ids.update(FALCON=7,MARIO=0,KIRBY=8,PUFF=10)
from tests.blitz_mips import symbols
labels=symbols(rom/'symbols.log')
def addr(n):return struct.unpack_from('>I',r.data,0x92610+4*ids[n])[0]
def param(n,a):
    mid=r.word(0x80128dd8+20*a if a<0xdc else labels["Character."+n+"_action_array"]+20*(a-0xdc))>>22
    entry=r.word(addr(n)+0x64)+mid*12
    return tuple(r.word(entry+i) for i in (0,4,8))
import tempfile,numpy as np
sys.path.insert(0,str(root/'scripts/ssb64_model'))
import model_files as mf,figatree as ft,jointanim as ja
tbl=compiled_file_table(r)
targets=json.loads((base.parent/'Dragonite/roster.json').read_text())
assert json.loads((base.parent/'Dragonite/reach.json').read_text())['sha256']==json.loads((base/'build.json').read_bytes())['rom_sha256']
def model(n):
    me,ce=[tbl[r.word(addr(n)+x)] for x in (0,12)]
    with tempfile.TemporaryDirectory(dir=d) as tmp:
        mp=Path(tmp)/'main';cp=Path(tmp)/'char'
        mp.write_bytes(bytes(me.extract('data')));cp.write_bytes(bytes(ce.extract('data')))
        return mf.load(mp,cp,me.tbl,me.res,ce.tbl)
def moves(n,at):
    # Overrides point at expansion memory. Inherited common moves use the
    # primary motion bank at +4 in the fighter definition.
    if 0x80400000<=at<0x80800000:
        data,at=r.data,r.offset(at)
    else:
        data=bytes(tbl[r.word(addr(n)+4)].extract('data'))
        assert 0<at<len(data)
    def word(p):
        return struct.unpack_from('>I',data,p)[0]
    t=0;active={};s=[]
    for _ in range(80):
        w=word(at);op=w>>26
        if w==0:break
        if op in (1,2):
            new=(t if op==1 else 0)+(w&0xffff)
            if new>100:raise ValueError('long wait')
            if active:s.extend((k,list(active.values())) for k in range(t,new))
            t=new
        elif op==3:
            rid=(w>>23)&7;j=((w>>13)&0x3ff)-4
            rad,x,y,z=struct.unpack_from('>Hhhh',data,at+4)
            if word(at+12)&3:active[rid]=(j,[x,y,z,1],rad/2)
            at+=16
        elif op==5:active.pop((w>>23)&7)
        elif op==6:active.clear()
        elif op==12:at+=4
        elif op==38:at+=12
        elif op not in (14,17,18,19,43,20,21,22,23,27,28,29,47,48):
            if s and not active:break
            raise ValueError('opcode '+str(op))
        at+=4
    if not s:raise ValueError('no active contact script')
    return s
def sample(n,f,a):
    fid,cmd,flags=param(n,a)
    events=moves(n,cmd)
    m=tbl[fid];data=bytes(m.extract('data'))
    joints=f.details['hi']['joints']
    arr,links=ft.pointer_array(data,m.tbl)
    order=ft.joint_order(f,flags)
    assert len(order)==len(arr) or (len(order)==25 and len(arr)==26 and flags==1),(len(order),len(arr),flags)
    tracks={}
    for j,at in zip(order,arr):
        if at and 4<=j<len(joints)+4:
            tracks[j-4]=ft.play(data,links,at,ja.rest_values(joints[j-4]),bool(flags&8),max_frames=events[-1][0]+1)['samples']
    vols=[]
    for t,hitboxes in events:
        world=[]
        for j in joints:
            tr=tracks.get(j.index)
            m=ja.matrix({k:x[min(t,len(x)-1)] for k,x in tr.items()} if tr else ja.rest_values(j))
            world.append(m if j.parent is None else world[j.parent]@m)
        for j,v,rad in hitboxes:
            assert j==-4 or 0<=j<len(world)
            vols.append([t,*(((world[j]@v if j!=-4 else np.array(v)))[:3]*targets[n]['scale']),rad])
    return np.array(vols)

names='BORIS SUBZERO SCORPION DRMUNDO SKELLINGTON'.split()
common=dict(zip(range(0xbe,0xd6),'jab1 jab2 dash ftH ftMH ft ftML ftL - ut - dt fsH fsMH fs fsML fsL us ds na fa ba ua da'.split()))
common.update({0xa6:'grab',0xeb:'usp',0xee:'uspair'})
def actions(n):
    actions=common.copy()
    if n in ('BORIS','SKELLINGTON'): actions[0xdc]='jab3'
    if n=='BORIS': actions[0xde]='rapid'
    actions.update({0x4f:'front',0x50:'back',0x5d:'ledgeQ',0x5f:'ledgeS'})
    if n in ('SUBZERO','SKELLINGTON'): actions[0xe6]='dsp'
    if n=='SKELLINGTON':actions[0xe7]='dspair'
    return {a:k for a,k in actions.items() if k!='-'}
def gaps(n,v,target,side=1,dy=0):
    b=np.array(targets[target]['frames'])[:, :,None,:]
    distance=targets[target]['jostle']+targets[n]['jostle']
    p=np.array([0,dy,distance*side]) - b[:,:,:,:3]*[side,-1,side]
    return (np.linalg.norm(v[None,None,:,1:4]-p,axis=-1)-v[None,None,:,4]-b[:,:,:,3]).min(axis=(1,2))
res={}
exclusions={}
for n in names:
    f=model(n)
    res[n]={}
    for a,key in actions(n).items():
        if not param(n,a)[0]:
            assert key in ('fsMH','fsML','front','back','ledgeQ','ledgeS')
            exclusions[n+' '+key]='unused entry without a motion descriptor'
            continue
        try:
            v=sample(n,f,a)
        except (AssertionError,ValueError,IndexError,struct.error,KeyError,RuntimeError) as ex:
            if 0x80400000<=param(n,a)[1]<0x80800000:
                raise
            exclusions[n+' '+key]='inherited script, '+str(ex)
            continue
        out={target:gaps(n,v,target).round(2).tolist() for target in ['KIRBY','PUFF','MARIO','FALCON','DONKEY']}
        res[n][key]=dict(action=hex(a),separation=out,volumes=v.round(2).tolist())
    print(n,len(res[n]),'actions')
save('reach-'+rom.parent.name,res)
print('Excluded',exclusions)
save('audit-'+rom.parent.name,dict(rom=rb['rom_sha256'],exclusions=exclusions))
