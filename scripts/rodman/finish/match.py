"""Compiled command, wrist, partner and ball checks for the court package."""
from pathlib import Path
import os,sys,json
ROOT=Path(__file__).resolve().parents[3]
sys.path[:0]=[str(ROOT),str(ROOT/'scripts/base_human')]
from scripts.rodman.foundation import audit as A,review as R,basketball
from scripts.base_human import throws
from tests import test_scorpion_grabs_runtime as grip
from scripts.subzero.rotation_cubic_v1 import FT

def check(out):
    assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
    info=A.read(out/'build.json')
    path=out/info['rom']
    labels=A.symbols(out/'logfile.log')
    r=throws.GrabImage(path)
    table=A.compiled_file_table(r)
    files=A.constants(out/'File.asm')
    print('Native cliff',flush=True)
    for i in [0x5fd,0x5fe,0x600,0x601,0x602,0x631,0x632,0x633]:
        b=bytes(table[i].extract('data'))
        ptrs,_=FT.pointer_array(b,FT.first_pointer_head(b))
        print(hex(i),len(ptrs),[FT.simulate16(b,x,200,stop=True)[1] for x in ptrs[:3]],flush=True)
        if i in [0x631,0x632]:
            (out/('cliff'+hex(i)+'.bin')).write_bytes(b)
    pkg=out/'Rodman'
    profile=A.read(pkg/'profile.json')
    ident=int(info['id'],16)
    hook=r.word(labels['Character.on_action_changed.table']+4*ident)
    assert hook==labels['Rodman.route_']
    labels['Rodman.RodmanGrabs.on_action_changed_']=hook
    avatar=A.read(out/'actors.json')['actors'][1]
    size=avatar['mesh']['scale']
    people={'Rodman':{'scale':size}}
    args=path,labels,table,people,profile
    result=throws.test_release(*args)
    print(result,flush=True)
    attach=throws.test_release(*args,paired=True)
    A.write(out/'wrist.json',dict(exit=result,attachments=attach))
    from paired_view import together,combined
    case=throws.HumanGrab()
    case.name='Rodman'
    case.rom,case.table,case.profile=r,table,profile
    case.struct,case.own_id=labels['Character.RODMAN_character_struct'],ident
    case.labels=dict(labels)
    for suffix in ('_action_array','_param_array'):
        case.labels['Character.SCORPION'+suffix]=labels['Character.RODMAN'+suffix]
    case.main=bytes(table[r.word(case.struct)].extract('data'))
    case.attrs=r.word(case.struct+0x60)
    case.size=size
    case.tracks={k:grip.decode_tracks(bytes(table[files['RODMAN_ANIM_'+k]].extract('data')),26)
                 for k in ('GRAB','GRAB_PULL','THROW_F','THROW_B')}
    poses=[]
    for slot,count in [('GRAB_PULL',15),('THROW_F',17),('THROW_B',19)]:
        poses.extend(together(case,'Rodman',size,slot,count))
    partner=avatar
    if (out/'heads.json').exists():
        partner=R.avatar(pkg,bodies=out/'bodies',head=A.read(out/'heads.json')[1])[0]
    duo=combined(avatar['mesh'],partner['mesh'],poses)
    A.write(out/'pair.json',duo)
    R.board(out/'pair.png',[duo,duo],[(1,'pair',i*2,-14) for i in (0,5,10,14,16,24,28,31,38,44,47,50)],4,269,228,.236)
    if (out/'checks.json').exists():basketball.run(out)
    if (out/'heads.json').exists():
        from scripts.rodman.finish.confirm import inspect
        inspect(out,r,labels,ident)
        if A.read(pkg/'court.json')['phase']==6:
            from scripts.rodman.polish import tests
            tests.check(out,r,labels,ident,table)
if __name__=='__main__':check(A.D/sys.argv[1])
