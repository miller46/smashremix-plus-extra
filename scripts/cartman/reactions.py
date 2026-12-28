"""Trace unmodified compatibility routes through the installed native file table."""
import sys
import json
import numpy as np
from source import ROOT,write
from display import floats,read,sheet
from expressions import FACES


def inherited(stage,rom,labels,table,common):
    sys.path.insert(0,str(ROOT/'scripts/ssb64_model'))
    import model_files as mf,figatree as ft,jointanim as ja
    pkg=stage/'package'
    f=mf.load(pkg/'main.bin',pkg/'character.bin',0x164,0,4)
    base=labels['Character.CARTMAN_character_struct']
    actions={v:k for k,v in common.items() if '.' not in k}
    gallery={}
    inventory={}
    for action in [*range(10),14,*range(0x25,0x39),*range(0x43,0x64),*range(0x98,0xa6),
                   0xab,0xac,0xb9,0xba,*range(0x64,0x98)]:
        name=actions.get(action,hex(action))
        motion=rom.word(0x80128dd8+20*action)>>22
        if motion>=rom.word(base+0x6c):
            inventory[name]=dict(action=action,unavailable='No direct animation row')
            continue
        row=rom.word(base+0x64)+12*motion
        file,flags=rom.word(row),rom.word(row+8)
        note=inventory[name]=dict(action=action,file=file,flags=hex(flags))
        if not file or file>=len(table):
            note['unavailable']='No standalone resource'
            continue
        try:
            d=bytes(table[file].extract('data'))
            track=ft.load(f,d,flags=flags)
            if track['frames']>600 or track['note']:
                note['unavailable']=track['note'] or 'Clock not resolved'
                continue
            frames=[]
            for t in range(track['frames']):
                w=[]
                for j in f.details['hi']['joints'][:25]:
                    curves=track['values'].get(f'joint_{j.index:02d}')
                    m=ja.matrix({c:v[t] for c,v in curves.items()} if curves else ja.rest_values(j))
                    w.append(w[j.parent]@m if j.parent is not None else m)
                for j in (4,5,10,*(v[0] for v in FACES.values())): w[j]=np.zeros((4,4))
                frames.append(np.array(w)[:,:3])
            assert np.isfinite(frames).all()
            gallery[name]=dict(world=floats(frames),n=len(frames),loop=track['loop'])
            note['frames']=len(frames)
        except (ValueError,IndexError,KeyError,AssertionError,NotImplementedError) as exc:
            note['unavailable']=repr(exc)
    write(stage/'candidate/inherited.json',inventory)
    actor=read(stage/'actor.json')
    actor.update(name='Native',clips=gallery)
    from scripts.cartman.viewer import player
    player(stage/'reactions.html',dict(name='',mesh=actor['mesh'],clips={}),actor,
           {k:'Inherited clip · Stage movement and engine-controlled poses excluded' for k in gallery},
           next(iter(gallery)))
    for i in range(0,len(gallery),14):
        rows=[(0,k,round((v['n']-1)*j/4),-78) for k,v in list(gallery.items())[i:i+14] for j in range(5)]
        sheet([actor],rows,stage/f'native-{i}.png',5,170,142,.118)
    print(len(gallery),'inherited clips reconstructed of',len(inventory),'routes inspected')
