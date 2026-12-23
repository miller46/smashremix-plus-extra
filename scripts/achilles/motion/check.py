"""Verify and render the staged native bytes, including hidden-track body offsets."""
from motion import *
from scripts.blitz_humanoid.animation import decode_track,unpack_pose
from scripts.achilles.native_audit import local,display_triangles
from scripts.build_bomberman_motion29 import inventory,digest
from scripts.scorpion.air_data import ROOT_PROGRAM_SHA
import os,struct,re,hashlib
assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
def read(p):return json.loads(p.read_bytes())
def write(p,x):p.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n',encoding='utf8')
info=read(DEST/'source-manifest.json')
def decode(slot):
    b=(DEST/'animations'/(slot+'.bin')).read_bytes()
    offsets=[4*x for x in struct.unpack_from('>52H',b)[1::2]]+[len(b)]
    start=int(slot in ROOT_PROGRAM_SHA or slot=='DASH_ATTACK' or slot in info.get('entrance_tracks',[]))
    if slot=='DASH_ATTACK':
        from scripts.scorpion.dash_layout import ROOT_SHA
        assert hashlib.sha256(b[offsets[0]:offsets[1]]).hexdigest()==ROOT_SHA
    elif slot in info.get('entrance_tracks',[]):
        from scripts.scorpion.entrance_native16 import neutral_root
        assert b[offsets[0]:offsets[1]]==neutral_root(info['animations'][slot]['report']['duration_ticks'])
    elif start:assert hashlib.sha256(b[offsets[0]:offsets[1]-2]).hexdigest()==ROOT_PROGRAM_SHA[slot]
    tracks=[decode_track(b[offsets[i]:offsets[i+1]]) for i in range(start,start+25)]
    a=info['animations'][slot]['report']
    assert all(t.duration==a['duration_ticks'] and t.loop==a['loop'] for t in tracks)
    for i in range(a['duration_ticks']+1):
        w=[]
        for j,tr in enumerate(tracks):
            m=np.array(local(unpack_pose(tr.sample(i))))
            w.append(w[PARENT[j]]@m if j else m)
        yield np.array(w)[:,:3]
def collect(extra=None,sample_extra=None,*,airborne=()):
    extra=extra or {}
    data=(DEST/'character.bin').read_bytes()
    palette={c:hot for k in P for c,hot in [swatch(k)]}
    metal={swatch(k)[0] for k in ('bronze','dark','gold','rim','steel','metal','silver')}
    points={}
    actor=dict(frames={},f=[])
    for j,offset in info['display_offsets'].items():
        for tri in display_triangles(data,offset):
            col=bytes(tri[0][1][:3]).hex()
            assert col in palette
            ids=[]
            for p,c in tri:
                ids.append(points.setdefault((int(j),*p),len(points)))
            actor['f'].append([*ids,col,palette[col],int(col in metal)])
    assert len(actor['f'])==info['triangles']
    actor['v']=list(points)
    packed=np.array(actor['v'])
    visible=set(packed[:,0])
    joints=coords[:,0].astype(int)
    assert visible==set(joints)
    # Compare transformed positions on every moving part after the native basis change.
    bind=[]
    for j,bone in enumerate(read(DEST/'profile.json')['joints']):
        b=bone['bind_local']
        m=np.array(local([*b['rotation_radians'],*b['translation'],*b['scale']]))
        bind.append(bind[PARENT[j]]@m if j else m)
    basis=np.array(bind)[:,:3,:3]
    native=np.einsum('nji,nj->ni',basis[joints],coords[:,1:])
    report={}
    for slot in info['animations']:
        frames=list(decode(slot))
        if slot not in CLIPS and slot not in extra and not slot.startswith('USP_'):continue
        n=len(frames)-1
        max_err=0
        low=1000
        for t,m in enumerate(frames):
            actor['frames'][slot+str(t)]=m.round(6).tolist()
            if slot not in CLIPS and slot not in extra:continue
            world=(sample_extra if slot in extra else build)(slot,t)[joints]
            got=m[joints]
            delta=(np.einsum('nij,nj->ni',got[:,:,:3],native)+got[:,:,3]-
                   np.einsum('nij,nj->ni',world[:,:,:3],coords[:,1:])-world[:,:,3])
            max_err=max(max_err,float(abs(delta).max()))
            actual=m[packed[:,0]]
            y=np.einsum('ni,ni->n',actual[:,1,:3],packed[:,1:])+actual[:,1,3]
            low=min(low,float(y.min()))
        if slot in CLIPS and CLIPS[slot][-1]:assert np.allclose(frames[0],frames[-1])
        if slot in extra and extra[slot][1]:assert np.allclose(frames[0],frames[-1])
        print(slot,'ticks',n,'error',round(max_err,2),'floor',round(low,1))
        report[slot]=dict(ticks=n,max_axis_error=max_err,low=low) if slot in CLIPS or slot in extra else dict(ticks=n)
    for a,b in [('USP_AIR','FALL_SPECIAL'),('USP_GROUND','FALL_SPECIAL'),('JUMP_F','FALL'),
                ('FALL','FALL_AERIAL'),('LANDING_LIGHT','IDLE'),('LANDING_HEAVY','IDLE'),
                ('LANDING_SPECIAL','IDLE'),('RUN_BRAKE','IDLE')]:
        last=actor['frames'][a+str(report[a]['ticks'])]
        first=actor['frames'][b+'0']
        # Euler branches can round differently on neighbouring clips. Check actual
        # endpoint distance across every packed vertex, including the spear tip.
        delta=(np.array(first)-last)[packed[:,0]]
        gap=np.einsum('nij,nj->ni',delta[:,:,:3],packed[:,1:])+delta[:,:,3]
        distance=float(np.max(np.linalg.norm(gap,axis=1)))
        report[a]['exit_to_'+b]=distance
        assert distance<3,(a,b,distance)
    write(OUT/'parity.json',report)
    assert max(c.get('max_axis_error',0) for c in report.values())<6
    # An airborne weapon may reach below the fighter's origin. Keep the floor
    # bound for every grounded motion, including the catch after an aerial.
    assert min(c.get('low',0) for k,c in report.items() if k not in airborne)>-3
    return actor

def verify(folder):
    sys.path.insert(0,str(ROOT/'tests'))
    from tests.css_native_files import compiled_file_table
    from tests.test_css_preview_runtime import CssRom
    from tests.blitz_mips import symbols
    from scripts.blitz.boot_check import audit
    from scripts.achilles.verify_animation_heap import verify as heap
    rom,sym=folder/'ssb64asm_extra.z64',folder/'symbols.log'
    receipt=read(folder/'build.json')
    assert digest(rom)==receipt['sha256'] and inventory(DEST)==receipt['inputs']
    image=CssRom(rom)
    table=compiled_file_table(image)
    base=symbols(sym)['Character.ACHILLES_character_struct']
    assert image.fighter_id(base)==int(receipt['id'],16)
    for name,off in [('main.bin',0),('character.bin',12)]:
        data=bytes(table[image.word(base+off)].extract('data'))
        assert data==(WORK/'build/extra_characters/Achilles'/name).read_bytes()
        if off:
            for j,key in info['display_offsets'].items():
                assert display_triangles(data,key)==display_triangles((DEST/name).read_bytes(),key)
    files={k:int(v,16) for k,v in re.findall(r'constant (\w+)\(0x([a-fA-F0-9]+)\)',(folder/'File.asm').read_text())}
    routes={}
    for slot in info['animations']:
        fid=files['ACHILLES_ANIM_'+slot]
        assert bytes(table[fid].extract('data'))==(DEST/'animations'/(slot+'.bin')).read_bytes()
        if slot not in CLIPS:continue
        action=CLIPS[slot][0] or {'FALL_SPECIAL':58,'LANDING_SPECIAL':59}[slot]
        for a in ([20,21] if action==20 else [action]):
            idx=image.word(0x80128DD8+20*a)>>22
            row=image.word(base+0x64)+12*idx
            flags=image.word(row+8)
            assert image.word(row)==fid and flags=={10:0,19:0x40000001,23:0x80000001,25:0x80000001}.get(a,1),(a,slot,fid,image.word(row),hex(flags))
            routes[a]=dict(slot=slot,resource=fid,flags=hex(flags),index=idx)
    write(folder/'routes.json',routes)
    print('Verified',len(info['animations']),'motion payloads and',len(routes),'action routes',flush=True)
    write(folder/'boot.json',audit(rom,sym))
    mem=heap(rom,sym)
    assert mem['pass_all'] and int(mem['fighter_id'],16)==int(receipt['id'],16)
    write(folder/'heap.json',mem)
    print('Checked boot and native allocation',mem['fighter_id'],mem['complete_motion_heap_bytes'])
if __name__=='__main__':
    if len(sys.argv)>1:verify(OUT/sys.argv[1])
    else:collect()
