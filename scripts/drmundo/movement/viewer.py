"""Portable, local comparison with decoded half-speed landings."""
from core import *
import subprocess
from scripts.blitz_humanoid.animation import decode_tracks,unpack_pose
from scripts.drmundo.native_recovery import local
import numpy as np
assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
dest=OUT/sys.argv[1]
actor=read(dest/'actor.json')
for prefix,pkg in [('old',SRC),('new',PKG)]:
    tracks=decode_tracks((pkg/'animations/LANDING_HEAVY.bin').read_bytes(),26)
    profile=read(pkg/'profile.json')
    frames=[]
    for n in range(23):
        world=[]
        for j in profile['joints']:
            m=np.asarray(local(unpack_pose(tracks[j['index']].sample(n*.5))))
            world.append(m if j['parent'] is None else world[j['parent']]@m)
        frames.append((np.asarray(world)[:,:3]*1.05).round(5).tolist())
    actor['motion'][prefix+'LANDING_HEAVY_HALF']=frames
page=(HERE/'view.html').read_text(encoding='utf8')
page=page.replace('/* RASTER */',(HERE.parent/'specials/draw.js').read_text())
page=page.replace('/* ACTOR */',json.dumps(actor,separators=(',',':')))
(dest/'index.html').write_text(page,encoding='utf8')
deps=Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules'
env=os.environ.copy()
if deps.is_dir():env['NODE_PATH']=str(deps)
subprocess.run(['node','--v8-pool-size=1',str(HERE/'playback.cjs'),str(dest)],env=env,check=True,timeout=250)
