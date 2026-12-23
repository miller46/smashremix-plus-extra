"""Read the action route, contact words, cues and charge clocks in the assembled ROM."""
from scripts.drmundo.ground.casebook import SLOTS,alias,marks,pack,read,save,digest
from scripts.blitz_humanoid.animation import decode_tracks
from scripts.drmundo.attack_data import ATTACKS
from scripts.drmundo.combat_data import COMBAT
import re

def verify_ground(folder,pkg,image,labels,files,kind,built):
    meta=read(pkg/'source-manifest.json')
    if 'ground' not in meta:return
    sound={k:int(v,16) for k,v in re.findall(r'constant (\w+)\(0x([a-fA-F0-9]+)\)',(built/'main.asm').read_text())}
    assert len({sound[k] for k in ['CLEAVER','GLOVE','HEW','CLANK']})==4
    frame_table=image.word(labels['ChargeSmashAttacks.frame_table']+kind*4)
    assert image.word(frame_table)==0x0b080a00
    info=meta['ground']['actions']
    assert set(SLOTS)==set(info)
    checks={}
    for s,(a,) in SLOTS.items():
        m=marks(meta,s)
        cid=files['DRMUNDO_ANIM_'+s]
        data=(pkg/'animations'/(s+'.bin')).read_bytes()
        assert meta['animations'][s]['sha256']==digest(pkg/'animations'/(s+'.bin'))
        if s=='DASH_ATTACK':
            body=bytes.fromhex(meta['dash_body_animation_hex'])
            assert pack(body,meta)==data
            data=body
        assert all(r.duration==m['END'] and not r.loop for r in decode_tracks(data,26).values())
        row=0x80128dd8+20*a
        address=labels['Character.DRMUNDO_param_array']+12*(image.word(row)>>22)
        scope='Dash' if a==192 else 'Combat' if a>=202 else 'Attacks'
        pc=labels['DrMundo'+scope+'Data.'+s.lower()]
        flags=0x40000001 if a==192 else 1
        assert [image.word(address+i) for i in (0,4,8)]==[cid,pc,flags]
        hits=[];ends=[];cues=[];jab=[]
        tick=0
        for _ in range(36):
            w=image.word(pc)
            op=w>>26
            pc+=4
            if not w:break
            if op==1:tick+=w&0x3ffffff
            elif op==2:tick=w&0x3ffffff
            elif op==3:
                def signed(x):return ((x+32768)&65535)-32768
                v,b,k,z=[image.word(pc+i) for i in (0,4,8,12)]
                pc+=16
                assert (w&15)==0 and (w>>20&7)==0
                hits.append(dict(t=tick,joint=w>>13&127,damage=w>>5&255,angle=k>>22&1023,
                    center=[signed(v),signed(b>>16),signed(b)],radius=v>>17,id=w>>23&7,sound=z>>17&15))
            elif op==6:ends.append(tick)
            elif op==22:jab.append([tick,w&255])
            elif op==14:cues.append([tick,'sound',w&65535])
            elif op==38:
                cues.append([tick,'effect',w>>10&255,w>>19&127])
                pc+=12
            elif op in (19,20):
                assert a==192 and (tick,w) in ((6,0x4c000029),(0,0x50000000))
            else:raise AssertionError((s,tick,hex(w)))
        else:raise AssertionError('unterminated '+s)
        assert ends==[0,m['HIT_OFF']]+([37] if s=='DSMASH' else [])
        assert jab==([[0,0],[14,1]] if a==190 else [[0,0]] if a==191 else [])
        assert [b['t'] for b in hits]==[m['HIT_ON']]+([9] if a==192 else [32] if s=='DSMASH' else [])
        if a==192:
            assert [(b['joint'],b['id'],b['damage'],b['radius']) for b in hits]==[(16,0,12,284),(14,1,8,142)]
        else:
            tuning=(COMBAT if a>=202 else ATTACKS)[alias(s)]
            for i,h in enumerate(hits):
                expected=(10,[70,-16,-11],99) if a==190 or i else (16,[-2,-148,-56],276)
                assert (h['joint'],h['center'],h['radius'])==expected
                assert (h['damage'],h['angle'])==(tuning['damage'],tuning['angle'])
        checks[s]=dict(action=a,file=cid,hits=hits,cues=cues,marks=m,flags=flags,
            callbacks=[image.word(row+i) for i in [4,8,12,16]],clears=ends)
    assert len(set(r['file'] for r in checks.values()))==17
    save(folder/'ground.json',dict(sha256=digest(folder/'ssb64asm_extra.z64'),actions=checks,
        sounds={k:sound[k] for k in ('GLOVE','HEW','CLEAVER','CLANK')}))
    print('All 17 ground routes, damage windows and charge points verified.')
