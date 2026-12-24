"""Export only the four moving joints of the hand-authored hold to the A8 update.
The native sentinel keeps the pull pose. No status, timer or input writes here.
"""
from scripts.drmundo.grapple.clinic import *
from scripts.blitz_humanoid.animation import decode_tracks
import struct
PARTS=(8,10,11,12)

def rotations(hold,pull):
    motion=decode_tracks(bytes.fromhex(hold['data']),26)
    start=decode_tracks(pull,26)
    assert not motion[0].loop and motion[0].duration==60
    rows=[]
    for t in range(61):
        row=[]
        for j,track in motion.items():
            key=track.sample(t)
            rest=start[j].sample(18)
            if j not in PARTS or t==0:assert key==rest,(j,t,key,rest)
            else:assert key[3:]==rest[3:]
        for j in PARTS:
            row.extend(struct.unpack('>3I',struct.pack('>3f',*(v/512 for v in motion[j].sample(t)[:3]))))
        rows.append(row)
    # Alternative Euler branches at the last sample represent the same pose.
    # Match the transfer into the two throw clips bit for bit.
    rows[-1]=rows[0].copy()
    return rows

def write_hold(meta):
    rows=rotations(meta['grapple']['hold'],(PKG/'animations/GRAB_PULL.bin').read_bytes())
    code="""    // Native GrabWait keeps the completed pull animation. Only move the
    // head and the cleaver arm. Never write to the palm or victim.
    scope inspect_: {
        lw t0,0x84(a0)
        beqz t0,_end
        nop
        lw t1,4(t0)
        bne t1,a0,_end
        nop
        lw t1,8(t0)
        lli t2,Character.id.DRMUNDO
        bne t1,t2,_end
        nop
        lw t1,0x24(t0)
        lli t2,Action.GrabWait
        bne t1,t2,_end
        nop
        lw t1,0x840(t0)
        beqz t1,_end
        nop
        lw t1,0xB18(t0) // The engine owns the countdown and default throw.
        sltiu t2,t1,61
        beqz t2,_end
        nop
        lli t2,60
        subu t1,t2,t1
        sll t2,t1,5
        sll t1,t1,4
        addu t1,t1,t2
        li t2,inspection
        addu t2,t2,t1
"""
    for i,j in enumerate(PARTS):
        code+=f"""        lw t{3+i},0x{0x8e8+(4+j)*4:X}(t0)
        beqz t{3+i},_end
        nop
        lw t1,4(t{3+i})
        bne t1,a0,_end
        nop
"""
    for i,j in enumerate(PARTS):
        for k in range(3):
            code+=f"        lw t1,0x{i*12+k*4:X}(t2)\n        sw t1,0x{48+k*4:X}(t{3+i})\n"
    code+="""        _end:
        jr ra
        nop
    }
    inspection:
"""
    for row in rows:
        code+='    dw '+','.join(f'0x{v:08X}' for v in row)+'\n'
    asm=(SRC/'DrMundoGrabs.asm').read_bytes()
    old=b'        li t0,wait_interrupt_'
    assert asm.count(old)==1 and asm.count(b'sw t0,0x9DC(a0)')==1 and b'0x9D8(a0)' not in asm
    asm=asm.replace(old,b'        li t0,inspect_\r\n        sw t0,0x9D4(a0) // visual update only\r\n'+old)
    key=b'    scope pull_main_:'
    assert asm.count(key)==1
    asm=asm.replace(key,code.replace('\n','\r\n').encode('ascii')+key)
    asm=asm.replace(b'holds the exact terminal Pull pose.',b'keeps the pull pose under the four-joint inspection.')
    path=PKG/'DrMundoGrabs.asm'
    path.write_bytes(asm)
    meta['grab_runtime_identity']['artifact_sha256']=digest(path)

def cues(meta):
    glove='Moveset.SFX(MundoSounds.FGM.GLOVE)'
    boots='Moveset.SFX(MundoSounds.FGM.BOOTS)'
    dust='Moveset.CREATE_GFX(0,18,0,12,96,16,0,22)'
    # Keep the native capture and release sounds. A palm swish precedes
    # the search, a short stomp marks the launch. No extra hit or damage.
    events={'GRAB':{8:[glove]},'GRAB_PULL':{5:[boots]},
        'THROW_F':{16:[glove],19:[boots,dust]},
        'THROW_B':{15:[boots,dust],18:['Moveset.SFX(MundoSounds.FGM.HEW)']}}
    meta['grapple']['cues']=events
    import re
    text=(SRC/'grabs_data.asm').read_text()
    for s in SLOTS:
        label='    '+s.lower()+':'
        before,after=text.split(label)
        body,tail=after.split('    Moveset.END()',1)
        timeline={}
        t=0
        for line in body.strip().splitlines():
            wait=re.fullmatch(r'Moveset.WAIT\((\d+)\)',line.strip())
            if wait:t+=int(wait[1])
            else:timeline.setdefault(t,[]).append(line.strip())
        lines=[before+label]
        tick=0
        for t in sorted(timeline.keys()|events[s].keys()):
            if t>tick:lines.append(f'    Moveset.WAIT({t-tick})')
            lines.extend('    '+cmd for cmd in timeline.get(t,[])+events[s].get(t,[]))
            tick=t
        text='\n'.join(lines)+'\n    Moveset.END()'+tail
    path=PKG/'grabs_data.asm'
    path.write_text(text,newline='\r\n' if b'\r\n' in (SRC/path.name).read_bytes() else '\n')
