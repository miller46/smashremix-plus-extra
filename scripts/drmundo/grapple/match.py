"""Dream Land check with the R44 native four-port setup (codex/throws-r44).
Use the scoped ROM's real receipts and dynamic ID. Begin from a native search,
then wait for engine collision, a hold, stick input, damage and both jumps.
"""
from clinic import *
from scripts.check_throw_pair import prepare,log,signed
from tests.blitz_mips import symbols
from scripts.drmundo.grapple.hold import rotations
import shutil,atexit

d=dest()
boot=read(d/'boot.json')
receipt=read(d/'build.json')
assert digest(d/'ssb64asm_extra.z64')==boot['rom_sha256']==receipt['sha256']
assert digest(d/'symbols.log')==boot['symbols_sha256']
vs=d/'match'
vs.mkdir(exist_ok=True)
for file in ('ssb64asm_extra.z64','symbols.log'):
    if not (vs/file).exists():shutil.copy2(d/file,vs/file)
# The shared runner expects the ROM and symbol digests under the full roster
# receipt names. Preserve both source receipts separately in the parent.
save(vs/'build.json',dict(rom_sha256=boot['rom_sha256'],symbols_sha256=boot['symbols_sha256'],
    packages={'DRMUNDO':receipt['id']}))
opponent=int(sys.argv[2])
face=int(sys.argv[3])
wait=int(sys.argv[5]) if len(sys.argv)>5 else 24
assert 0<=wait<=58 and face in (-1,1)
q,run,actors,sha=prepare(vs,'DrMundo',opponent,int(sys.argv[4]),face)
(obj,owner),(victim,target)=actors[:2]
labels=symbols(d/'symbols.log')
expected=rotations(read(PKG/'source-manifest.json')['grapple']['hold'],(PKG/'animations/GRAB_PULL.bin').read_bytes())
frames=[];events=[];observed=[]
name='forward' if face>0 else 'back'
def trace():
    save(vs/(name+'-trace.json'),dict(sha256=sha,opponent=opponent,facing=face,
        frames=frames,events=events,inspection=observed))
atexit.register(trace)
watched={0x800e6f24,0x8014afd0,0x800ea248,labels['DrMundoGrabs.inspect_']}
def watch(pc):
    if pc in watched:
        events.append([len(frames),hex(pc),hex(q.r[4]),hex(q.r[5])])
q.native_entry_observer=watch
def step():
    run(0x8000a5e4)
    state=[]
    for g,fp in actors:
        assert q.read(g+0x84)==fp
        root=q.read(g+0x74)
        state.append(dict(act=q.read(fp+0x24),damage=q.read(fp+0x2c),
            x=round(q.float_at(root+0x1c),2),y=round(q.float_at(root+0x20),2),air=q.read(fp+0x14c)))
    frames.append(state)
    if len(frames)%12==0:log(len(frames),state[:2])
    return state
for t in range(30):
    state=step()
    if t>=2 and not any(f['air'] for f in state[:2]):break
for g,fp in actors:run(0x800e7f68,g)
run(0x80149ba8,obj)
for _ in range(46):
    state=step()
    if state[0]['act']==168 and state[1]['act']==172:break
    assert state[0]['act']!=10,('miss',state)
else:raise AssertionError('no wait')
assert q.read(owner+0x840)==victim and q.read(target+0x844)==obj
assert q.read(owner+0x9d8)==0 and q.read(owner+0x9dc)==labels['DrMundoGrabs.wait_interrupt_']
for t in range(wait):
    step()
    sample=[q.read(q.read(owner+0x8e8+4*(j+4))+off) for j in (8,10,11,12) for off in (48,52,56)]
    observed.append(expected.index(sample) if sample in expected else -1)
log('hold motion',observed)
assert signed(q.read(owner+0x44))==face
q.write(0x80045230,80,1)
state=step()
q.write(0x80045230,0,1)
assert state[0]['act']==(169 if face>0 else 170)
for t in range(110):
    state=step()
    if state[0]['act']==10 and state[1]['act'] in (10,26,57):break
else:raise AssertionError('no recovery')
assert all(not q.read(fp+k) for _,fp in actors for k in (0x840,0x844))
assert sum(pc=='0x8014afd0' for _,pc,_,_ in events)==1
assert sum(pc=='0x800ea248' and arg==hex(target) for _,pc,arg,_ in events)==1
assert sum(pc=='0x800e6f24' and arg==hex(obj) and val in ('0xa9','0xaa') for _,pc,arg,val in events)==1
assert [p['damage'] for p in state]==[0,9 if face>0 else 10,0,0]
for port in (0,1):q.write(0x80045228+port*10,8,2)
for _ in range(12):
    prev=state
    state=step()
    if all(f['air'] and f['y']>p['y'] for f,p in zip(state[:2],prev)):break
else:raise AssertionError('no jump')
for port in (0,1):q.write(0x80045228+port*10,0,2)
state=step()
assert all(p['air'] and p['act'] not in (10,26,57) for p in state[:2])
assert observed==list(range(1,wait+1)),observed
release,=[tick for tick,pc,*_ in events if pc=='0x8014afd0']
assert frames[-1][1]['x']>frames[release][1]['x']
save(d/('match-'+name+'.json'),dict(sha256=sha,opponent=opponent,facing=face,
    frames=frames,events=events,inspection=observed,jumps=True,release=release,passed=True))
log('passed contact, animation, one launch and two jumps')
