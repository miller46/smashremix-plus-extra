"""Sample common inherited states from the fitted native bank using the project reader."""
from review import *
from scripts.drmundo import prepare_packed_bank_review as bank
lease()
folder=OUT/sys.argv[1]
base=ROOT/'artifacts/drmundo'
report=next(x.parent for x in base.glob('dragonite-*/inherited_bank/retarget-report.json')
            if sha(x)==sha(OUT/'bank.json'))
result=folder/'native.json'
states=dict(SHIELD_ON=0x98,ROLL_F=0x9c,HURT_HIGH=0x25,HURT_LOW=0x2d,TUMBLE=0x39,
    TECH=0x51,GET_UP=0x48,CLIFF=0x55,THROW_ITEM=0x6a,PICK_UP=0x65,REVIVE=9)
bank.STATES={k:('motion',v) for k,v in states.items()}
sys.argv=['review','--inventory-dir',base/'classic-11.11/inherited-bank-v1','--retarget-dir',report,
          '--profile',PKG/'profile.json','--old-profile',ABI/'native-original-profile.json',
          '--donor',OUT,'--output',result,'--sample-stride','2']
sys.argv=list(map(str,sys.argv))
bank.main()
native=read(result)
clips={};frames=[];labels=[]
for slot,clip in native['clips'].items():
    assert sha(PKG/'animations'/(clip['packed_asset']+'.bin'))==clip['packed_sha256']
    poses=[]
    for sample in clip['samples']:
        world=[]
        for i,trs in enumerate(sample['local_trs'][:25]):
            m=bank.JA.matrix(dict(zip(bank.CHANNELS,trs)))
            world.append(m if not i else world[parent[i]]@m)
        poses.append(np.stack(world)[:,:3,:])
    clips[slot]=np.stack(poses)
    for i in np.linspace(0,len(poses)-1,6).round().astype(int).tolist():
        frames.append((0,slot,i,-90))
        labels.append(slot+' '+str(clip['samples'][i]['frame']))
print('Skipped',native['skipped'])
sheet(raster([actor(clips=clips)],frames,172,.090,.76),6,folder/'Reactions.png',labels)
