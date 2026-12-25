"""One serialized job verifies a scoped build. Preserve independent failures."""
from body import *
import subprocess
lease()
version=sys.argv[1]
folder=OUT/version
assert folder.parent==OUT and (folder/'build.json').is_file()
checks=['size','flight','check','contact','reach','release']
if '--preview' in sys.argv:checks+=['preview','transitions','reactions','reel','match','water_review','tail_review','continuity','player']
result={}
for name in checks:
    path=Path(__file__).parent
    cmd=['node',path/'player_test.cjs',version] if name=='player' else [sys.executable,'-B','-u',path/(name+'.py'),version]
    r=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,cwd=ROOT)
    (folder/(name+'.log')).write_bytes(r.stdout)
    result[name]=r.returncode
    print(name,r.returncode,r.stdout.decode(errors='replace')[-(620 if r.returncode else 112):].strip(),flush=True)
write(folder/'verification.json',dict(sha256=read(folder/'build.json')['sha256'],checks=result))
if any(result.values()):raise SystemExit('Failed '+str([k for k,v in result.items() if v]))
