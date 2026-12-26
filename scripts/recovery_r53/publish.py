"""Promote only the R53 image covered by both inherited and new checks."""
import runpy
from build import ROOT, HERE, BASE, D, C, A, b, parent, read, digest


def review(result):
    previous=read(BASE/'candidate/qualification.json')
    assert previous['passed'] and previous['version']=='R52'
    assert previous['rom']==digest(ROOT/'Playtest'/previous['release'])
    for field in ['extras','save_layout','bonus_order','gates','fighter_slots']:
        assert result[field]==previous[field],field
    old,new=read(BASE/'candidate/sources.json'),read(C/'sources.json')
    delta=read(C/'r53.json')
    assert set(delta)=={'Scorpion','Mises','Blitz','Achilles','Kamek','Gyarados','Gengar'}
    assert old.keys()==new.keys()
    for n in new:
        assert old[n].keys()==new[n].keys()
        assert {k:v for k,v in new[n].items() if v!=old[n][k]}==delta.get(n,{}),n
    sha=result['rom']
    charge,taps,combat,cpu=[read(C/(file+'.json')) for file in ('charge','taps','combat','cpu')]
    art=read(D/'review/receipt.json')
    assert all(row['rom']==sha for row in (charge,taps,combat,cpu,art))
    assert art['parent']==previous['rom'] and len(art['clips'])==30
    for clip in art['clips']:
        assert (D/'review'/(clip['file']+'.frames.png')).is_file()
    assert charge['passed'] and [row['percent'] for row in charge['ticks'][-1]]==[0,19,0,20]
    assert taps['passed'] and len(taps['thrusts'])==3
    assert sorted({row[1]['percent'] for row in taps['ticks']})==[0,3,8,10,12,14]
    assert sorted({row[3]['percent'] for row in taps['ticks']})==[0,3,6]
    assert all(row['action']=='0xa' for row in taps['ticks'][-1][::2])
    assert len(combat['GYARADOS'])==16 and len(combat['windows'])==18 and len(combat['input'])==8
    assert cpu['ids']==132 and cpu['capacity']==24 and len(cpu['tests'])==7
    assert cpu['max_ground']<=24 and cpu['max_air']<=24
    assert all(test['fixed'] and 'routine' in test for test in cpu['tests'])
    roster=read(C/'recovery-screen.json')
    assert roster['R53']['rom']==sha and roster['R52']['rom']==previous['rom']
    assert set(roster['R53']['roster'])==set(new)
    assert list(roster['C01']['roster'])==['Clippy']
    assert roster['C01']['rom']==read(A/'clippy-c01/candidate/qualification.json')['rom']
    boot=read(C/'boot.json')
    assert (C/'Project64.rdb').read_text().startswith('[{crc1}-{crc2}-C:{country}]'.format(**boot))
    result.update(version='R53',parent=previous['rom'],delta_from_parent=delta,
                  cpu_replays=7,combat_windows=18,review_clips=30,matched_scenes=['taps','charge'],
                  screen=len(new),separate_screen=['Clippy'])


if __name__=='__main__':
    b.lease()
    parent.release_review=review
    runpy.run_path(str(HERE.parent/'polish_r51/publish.py'),run_name='__main__')
