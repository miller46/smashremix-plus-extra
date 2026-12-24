"""Build a portable M07b/M08 comparison from the verified packed motions."""
from clinic import *
import base64,subprocess
dest=dest()
actor=read(dest/'duet.json')
report=read(dest/'chains.json')
assert report['sha256']==digest(dest/'ssb64asm_extra.z64')
assert files(PKG)==read(dest/'build.json')['inputs']
actor['cues']=read(PKG/'source-manifest.json')['grapple']['cues']
report['sounds']={s:s for s in ('GLOVE','BOOTS','HEW')}
assert report['runs'] and len(report['runs'])==26
actor['sounds']={n:base64.b64encode((PKG/'sounds'/(s.lower()+'.wav')).read_bytes()).decode()
    for s,n in report['sounds'].items()}
page=(HERE/'view.html').read_text(encoding='utf8')
page=page.replace('M08',dest.name)
page=page.replace('/* RASTER */',(HERE.parent/'specials/draw.js').read_text())
page=page.replace('/* ACTOR */',json.dumps(actor,separators=(',',':')))
(dest/'index.html').write_text(page,encoding='utf8')
deps=Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules'
env=os.environ.copy()
if deps.is_dir():env['NODE_PATH']=str(deps)
subprocess.run(['node','--v8-pool-size=1',str(HERE/'playback.cjs'),str(dest)],env=env,check=True,timeout=250)
