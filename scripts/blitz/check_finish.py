"""Check the compiled Blitz animation set and player-visible finishing changes.

Run under heavy_resource.py against a build-blitz.ps1 capture. All positions
are rig-space model units. No simulation of stage travel or player input.
"""
from pathlib import Path
import argparse
import json
import re
import struct
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from SSB import N64, SSBtbl, NALE, NALEnum, fetch
from scripts.blitz.audit_movement_boundaries_v1 import pose, sha
from scripts.blitz.validate_rom import animation_tracks, load_symbols


def inspect_capture(directory):
    pointer = directory/'capture.txt'
    receipt = Path(pointer.read_text().strip()) if pointer.exists() else directory/'build.json'
    build = json.loads(receipt.read_bytes())
    export = json.loads(Path(build['export_manifest']).read_bytes())
    report = json.loads(Path(export['exporter_report']).read_bytes())
    rom = Path(build['captured_rom']).read_bytes()
    if sha(rom)!=build['rom_sha256'].lower():
        raise ValueError('Wrong ROM for this receipt')
    symbols = load_symbols(Path(build['symbols']))
    def address(key):
        return symbols[key] - 0x80400000 + 0x2C00000
    owners = [k for k in range(256) if struct.unpack_from('>I',rom,0x92610+4*k)[0]
              == symbols['Character.BLITZ_character_struct']]
    fighter, = owners
    src = Path(build['processed_package'])/'main.asm'
    sound = {k:int(v,16) for k,v in re.findall(
        r'constant (PADS|ANNOUNCER)\(0x([0-9a-fA-F]+)\)',src.read_text())}
    css = struct.unpack_from('>H',rom,address('CharacterSelect.fgm_table')+2*fighter)[0]
    results = struct.unpack_from('>I',rom,address('Character.winner_fgm.table')+4*fighter)[0]
    taunt = struct.unpack_from('>5I',rom,address('BlitzActing.taunt'))
    samples = {}
    for name in ['announcer','pads']:
        aifc=(ROOT/'extra_characters/Blitz/sounds'/(name+'.aifc')).read_bytes()
        size=struct.unpack_from('>I',aifc,0xf4)[0]-8
        if aifc[0xf0:0xf4]!=b'SSND' or size<1 or len(aifc)<256+size:
            raise ValueError('Unexpected sound header')
        samples[name] = rom.find(aifc[256:256+size])
    image = N64(rom)
    table = SSBtbl.fromROM(image, pos=fetch(image,NALE[0][1][0]), num=image.getASMvalue(*NALEnum[0]))
    main_id = struct.unpack_from('>I',rom,address('Character.BLITZ_character_struct'))[0]
    main = bytes(table[main_id].extract('data'))
    attr = main.rfind(bytes.fromhex("00640064")) - 228
    if attr < 0:
        raise ValueError('No attribute block in compiled main file')
    jumps = struct.unpack_from('>2f',main,attr+0x3C)
    ids = dict(re.findall(r'constant BLITZ_ANIM_(\w+)\(0x([0-9A-Fa-f]+)\)',(directory/'File.asm').read_text()))
    if set(ids)!=set(report['animations']):
        raise ValueError('Incomplete animation registry')
    joints = json.loads((ROOT/'extra_characters/Blitz/profile.json').read_bytes())['joints']
    positions = {}
    loops = {}
    names = {j['name']:j['index'] for j in joints}
    for slot, value in ids.items():
        data=bytes(table[int(value,16)].extract('data'))
        ref=report['animations'][slot]
        if sha(data)!=ref['sha256']:
            raise ValueError(f'{slot} differs from the saved export')
        tracks=animation_tracks(data,ref)
        n=ref['duration_ticks']
        positions[slot]=np.stack([pose(tracks,joints,t)[0][:,:3,3] for t in range(n+1)])
        if ref['loop']:
            if any(tr.initial!=tr.final for tr in tracks.values()):
                raise ValueError(f'{slot} does not close')
            loops[slot]=float(np.ptp(positions[slot],axis=0).max())

    def segment(slot,part,axis):
        return positions[slot][:,names[part],axis]
    def delta(a,frame,b):
        return float(np.linalg.norm(positions[a][frame]-positions[b][0],axis=1).max())
    markers={s:r['markers'] for s,r in report['animations'].items()}
    launch=markers['DSP_GROUND']['LAUNCH']
    feet={}
    for side in ('L','R'):
        heel=positions['DSP_GROUND'][:launch+1,names['foot.'+side]]
        feet[side]={'min_height':float(heel[:,1].min()),'max_height':float(heel[:,1].max()),
                    'forward_range':float(np.ptp(heel[:,2]))}
    joins = [
        ('CROUCH',-1,'CROUCH_IDLE'),('CROUCH_IDLE',-1,'CROUCH_END'),
        ('CROUCH_END',-1,'IDLE'),('DSP_GROUND',-1,'IDLE'),
        ('DSP_AIR',-1,'FALL'),('USP_GROUND',-1,'FALL_SPECIAL'),
        ('USP_AIR',-1,'FALL_SPECIAL'),('FALL_SPECIAL',-1,'LANDING_SPECIAL'),
        ('JAB1',markers['JAB1']['CHAIN_OPEN'],'JAB2'),
        ('JAB2',markers['JAB2']['CHAIN_OPEN'],'JAB3'),
        ('ENTRY',-1,'IDLE'),('TAUNT',-1,'IDLE')]
    for k in 'NFBUD':
        joins += [(k+'AIR',-1,'FALL'),('LANDING_AIR_'+k,-1,'IDLE')]
    joins.extend([
        ('JUMP_SQUAT',-1,'JUMP'),('JUMP_SQUAT',-1,'JUMP_BACK'),
        ('JUMP',-1,'FALL'),('JUMP_BACK',-1,'FALL'),
        ('JUMP_AERIAL',-1,'FALL'),('JUMP_AERIAL_BACK',-1,'FALL'),
        ('FALL',-1,'LANDING'),('LANDING',-1,'IDLE'),('LANDING_SPECIAL',-1,'IDLE'),
        ('SHIELD_ON',-1,'SHIELD'),('SHIELD',-1,'SHIELD_OFF'),('SHIELD_OFF',-1,'IDLE'),
        ('LEDGE_ATTACK_QUICK_1',-1,'LEDGE_ATTACK_QUICK_2'),
        ('LEDGE_ATTACK_SLOW_1',-1,'LEDGE_ATTACK_SLOW_2'),
        ('NSP_GROUND',-1,'IDLE'),('NSP_AIR',-1,'FALL'),
        ('TURN_RUN',-1,'RUN'),('RUN_BRAKE',-1,'IDLE')])
    gaps={f'{a}[{t}] to {b}':delta(a,t,b) for a,t,b in joins}
    def active(slot):
        return positions[slot][markers[slot]['HIT_1_ON']:markers[slot]['HIT_1_OFF']]
    helmet_clearance = float(np.min(active('NAIR')[:,names['head'],1] -
        np.max(active('NAIR')[:,[names['foot.L'],names['foot.R']],1],axis=1)))
    rear_reach = float(np.max(active('BAIR')[:,names['hand.L'],2]))
    glove = segment('CROUCH_IDLE','hand.R',1)
    clack = 0x38000000 | sound['PADS']
    checks={
        'neutral air cleats below helmet':helmet_clearance>150,
        'back air glove extends past rear boot':rear_reach<-250 and np.all(
            active('BAIR')[:,names['hand.L'],2] <
            np.min(active('BAIR')[:,[names['foot.L'],names['foot.R']],2],axis=1)),
        'three point glove inside lower shin height':0<float(glove.min())<=float(glove.max())<90,
        'shorter jump impulse':np.allclose(jumps,(.88,21.12)),
        'call on select and win':css==results==sound['ANNOUNCER']!=sound['PADS'],
        'both sound samples in ROM':all(v>=0 for v in samples.values()),
        'pad sounds on ticks 24 and 36':taunt==(0x04000018,clack,0x0400000C,clack,0),
        'held crouch moves':loops['CROUCH_IDLE']>5,
        'post-recovery fall moves':loops['FALL_SPECIAL']>10,
        'second stiff arm stays upright':float(segment('JAB2','pelvis',1).min())>285,
        'crouch drops the helmet':float(segment('IDLE','head',1).mean()-segment('CROUCH_IDLE','head',1).mean())>60,
        'launch and brake retained':launch==9 and markers['DSP_GROUND']['BRAKE']==26,
        'load cleats before launch':all(0<v['min_height'] and v['max_height']<48 and v['forward_range']<70 for v in feet.values()),
        'five distinct landing packets':len({report['animations']['LANDING_AIR_'+k]['sha256'] for k in 'NFBUD'})==5,
        'both throw releases retained':markers['THROW_F']['THROW_RELEASE']==20 and markers['THROW_B']['THROW_RELEASE']==22,
        'forward and back releases separate':segment('THROW_B','hand.R',2)[22]<0<segment('THROW_F','hand.R',2)[20],
        'joins within two model units':max(gaps.values())<2,
    }
    return dict(rom=sha(rom),fighter=hex(fighter),sound=sound,sample_offsets=samples,packets=len(positions),checks={k:bool(v) for k,v in checks.items()},
                jump_impulse=jumps,loops=loops,ground_tackle=feet,jab2_min_height=float(segment('JAB2','pelvis',1).min()),
                minimum_helmet_clearance=helmet_clearance,back_air_least_reach=rear_reach,
                crouch_glove_height=[float(glove.min()),float(glove.max())],
                transitions=gaps,manual_acceptance=False)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('capture',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    result=inspect_capture(args.capture)
    args.output.write_text(json.dumps(result,indent=2)+'\n')
    print(result['checks'])
    raise SystemExit(0 if all(result['checks'].values()) else 1)
