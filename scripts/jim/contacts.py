"""Measure compiled boxes with R53's captured resting opponents, not a hit simulation."""
from scripts.contact_r52 import audit
from source import NAME, ROOT, write
import json


def reactions(out,scan):
    """Body tracks only. Do not infer a shield overlay, ledge position or item attachment."""
    import numpy as np
    from scripts.jim.preview import strip, floats
    actor=json.loads((out/'actor.json').read_bytes())
    clips={}
    omitted={}
    for action,name in [(0x99,'GUARD'),(0x9c,'ROLL_F'),(0x9d,'ROLL_B'),(0x29,'MID_HURT'),
                        (0x37,'TUMBLE'),(0x49,'TECH_F'),(0x48,'STAND'),(0x55,'LEDGE'),
                        (0x5d,'LEDGE_HIT'),(0x64,'PICK_UP'),(0x6a,'THROW_ITEM'),
                        (0x03,'SCREEN_KO'),(0x09,'REBIRTH')]:
        fid,cmd,flags=scan.route(action)
        if not fid or fid>=len(scan.table):
            omitted[name]='Dynamic or absent motion slot'
            continue
        try:
            pose=scan.frames(fid,flags,24)
            data=np.array([pose(t)[:25] for t in range(24)])
            if data.shape!=(24,25,4,4) or not np.isfinite(data).all():raise ValueError('invalid transform')
            clips[name]=dict(n=24,world=floats(data[:,:,:3]))
        except (ValueError,RuntimeError,KeyError,IndexError,AssertionError) as e:
            omitted[name]=str(e)
    write(out/'candidate/inherited.json',dict(slots=list(clips),omitted=omitted))
    if clips:
        strip([dict(actor,clips=clips,name='')],[(0,k,t,-90) for k in clips for t in (1,8,17)],
              out/'inherited.png',columns=6,w=176,h=186,scale=.183)


def check(out,rom,labels,table,fighter):
    archive=ROOT/'artifacts/recovery-r53/Dragonite/roster.json'
    if not archive.exists():
        print('R53 target samples unavailable')
        return
    audit.D=out
    scan=audit.Scan.__new__(audit.Scan)
    scan.rom,scan.labels,scan.table=rom,labels,table
    name=NAME.upper()
    scan.ids={name:fighter}
    scan.roster=json.loads(archive.read_bytes())
    # Donor jostle is unchanged. Model scale is the actual size multiplier.
    scale=json.loads((out/'package/person.json').read_bytes())['scale']
    scan.roster[name]=dict(id=fighter,scale=scale,jostle=scan.roster['FALCON']['jostle'])
    scan.start(name)
    rows={}
    attacks=list(audit.NAMES.items())
    if (out/'package/bolt.bin').exists():
        attacks.extend([(0xe6,'whip'),(0xe7,'air whip'),(0xeb,'spin'),(0xee,'air spin')])
    for action,k in attacks:
        if k.startswith(('rise','ledge')):continue
        fid,cmd,flags=scan.route(action)
        if not fid or not cmd or cmd==0x80000000:continue
        events=scan.commands(cmd)
        if not events:continue
        v=scan.sample(fid,flags,events)
        row=dict(window=[int(v[0,0]),int(v[-1,0])],boxes=len(v),closest={},tip=round(float(max(v[:,3]+v[:,4])),1))
        for other in audit.TARGETS:
            if k in ('na','fa','ba','ua','da'):
                d=scan.aerial(v,k,other)
            elif 'spin' in k:
                d=scan.aerial(v,'ua',other)
            elif k=='ds':
                d=max(scan.gaps(v,other).min(),scan.gaps(v,other,-1).min())
            else:d=scan.gaps(v,other).min()
            row['closest'][other]=round(float(d),1)
        rows[k]=row
    write(out/'candidate/contacts.json',rows)
    print('Contact gaps',[(k,v['closest']) for k,v in rows.items() if max(v['closest'].values())>0],flush=True)
    assert set('jab1 jab2 ft ut dt fs us ds na fa ba ua da grab dash'.split())<=set(rows)
    if 'whip' in rows:
        assert rows['whip']['window']==[16,20] and rows['spin']['window']==[9,33]
    if (out/'package/colors.json').exists():reactions(out,scan)
    return rows
