"""Compare compiled local hit spheres against identical R48/R49 idle poses."""
from pathlib import Path
import csv
import json
import sys

ROOT=Path(__file__).resolve().parents[2]
D=ROOT/'artifacts/contact-r49'
OUT=D/sys.argv[1]/'candidate'
def read(path):
    return json.loads(path.read_bytes())

before,after=[read(D/f'reach-{name}.json') for name in ('landing-r48',sys.argv[1])]
target=read(ROOT/'artifacts/landing-r48/Dragonite/roster.json')
sha=read(OUT/'build.json')['rom_sha256']
assert len(target)==128


def gap(vols,actor,other,side=1,dy=0,dist=None):
    """Minimum surface gap during the active window, per idle sample."""
    b=target[other]
    if dist is None:
        dist=target[actor]['jostle']+b['jostle']
    return [round(min(((x+side*a)**2+(y-h-dy)**2+(z+side*(f-dist))**2)**.5-r-size
                      for t,x,y,z,r in vols for a,h,f,size in pose),1)
            for pose in b['frames']]


def test(n,k,v,other):
    if k in ('ua','da','usp','uspair','ba','na','fa'):
        # Directional overlap only. Root travel, opponents' airborne poses,
        # landing and timing a moving opponent require a controller test.
        side=-1 if k=='ba' else 1
        if k in ('ua','da','usp','uspair'):
            shifts=range(-440,1,40) if k=='da' else range(160,801,40)
            distances=(0,120,240)
        else:
            shifts=range(-160,321,40)
            distances=(210,290,370)
        return min(min(gap(v,n,other,side,h,d)) for h in shifts for d in distances)
    return min(gap(v,n,other))


rows=[]
for n,actions in after.items():
    assert set(before[n])==set(actions)
    for key,case in actions.items():
        old,new=[data[n][key]['volumes'] for data in (before,after)]
        assert set(v[0] for v in old)==set(v[0] for v in new),(n,key)
        row=dict(fighter=n,action=key,start=int(new[0][0]),last=int(new[-1][0]),changed=old!=new)
        for label,v in (('R48',old),('R49',new)):
            for other in ('KIRBY','MARIO'):
                row[label+'_'+other]=test(n,key,v,other)
                if key=='ds':
                    row[label+'_'+other+'_rear']=min(gap(v,n,other,-1))
        rows.append(row)
    for key in ('jab1','jab2','ut','us','ft','dt','fs','ds','dash'):
        row=next(r for r in rows if r['fighter']==n and r['action']==key)
        assert row['R49_MARIO']<=0 and row['R49_KIRBY']<=0,row
    print(n,len(actions),sum(x['changed'] for x in rows if x['fighter']==n),
          'remaining +gap',[(r['action'],r['R49_KIRBY'],r['R49_MARIO']) for r in rows
          if r['fighter']==n and max(r['R49_MARIO'],r['R49_KIRBY'])>0])

with (OUT/'contact.csv').open('w',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=list(rows[0])+[a+'_'+b+'_rear' for a in ('R48','R49') for b in ('KIRBY','MARIO')])
    writer.writeheader()
    writer.writerows(rows)
report=dict(rom=sha,actions=len(rows),changed=sum(r['changed'] for r in rows),samples={})
for n,k in [('BORIS','ut'),('BORIS','us'),('SUBZERO','jab1'),('SCORPION','jab1'),('DRMUNDO','jab1'),('SKELLINGTON','jab1')]:
    volumes=[d[n][k]['volumes'] for d in (before,after)]
    out={}
    for label,v in zip(('R48','R49'),volumes):
        out[label]={t:gap(v,n,t) for t in target}
        print(n,k,label,'targets fully missed',sum(min(g)>0 for g in out[label].values()))
    for t in ('KIRBY','MARIO'):
        assert max(out['R49'][t])<0
    if n=='BORIS':
        assert max(y+r for _,x,y,z,r in volumes[1])>=max(y+r for _,x,y,z,r in volumes[0])-.1
    report['samples'][n+' '+k]=out
(OUT/'comparison.json').write_text(json.dumps(report,indent=2))
print('rear',[(r['fighter'],r['R49_KIRBY_rear'],r['R49_MARIO_rear']) for r in rows if r['action']=='ds'])
print(report['actions'],report['changed'])
