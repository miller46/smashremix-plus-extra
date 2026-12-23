"""Build a portable M06/M07 comparison from the verified packed motions."""
from ward import *
import base64,subprocess
dest=dest()
actor=read(dest/'actor.json')
report=read(dest/'air.json')
assert report['sha256']==digest(dest/'ssb64asm_extra.z64')
assert files(PKG)==read(dest/'build.json')['inputs']
actor['routes']=report['actions']
actor['sounds']={n:base64.b64encode((PKG/'sounds'/(s.lower()+'.wav')).read_bytes()).decode()
    for s,n in report['sounds'].items()}
page=(HERE/'view.html').read_text(encoding='utf8')
page=page.replace('M07',dest.name)
page=page.replace('/* RASTER */',(HERE.parent/'specials/draw.js').read_text())
page=page.replace('/* ACTOR */',json.dumps(actor,separators=(',',':')))
(dest/'index.html').write_text(page,encoding='utf8')
deps=Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules'
env=os.environ.copy()
if deps.is_dir():env['NODE_PATH']=str(deps)
subprocess.run(['node','--v8-pool-size=1',str(HERE/'playback.cjs'),str(dest)],env=env,check=True,timeout=250)
