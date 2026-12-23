"""Package a local file viewer. Test the same file in the installed browser."""
from build import *
assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
dest=OUT/sys.argv[1]
page=(HERE/'view.html').read_text(encoding='utf8')
page=page.replace('/* DRAW */',(HERE/'draw.js').read_text()).replace('/* DATA */',(dest/'actor.json').read_text())
(dest/'index.html').write_text(page,encoding='utf8')
deps=Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules'
env=os.environ.copy()
if deps.is_dir():env['NODE_PATH']=str(deps)
subprocess.run(['node','--v8-pool-size=1',str(HERE/'playback.cjs'),str(dest)],env=env,check=True,timeout=150)
