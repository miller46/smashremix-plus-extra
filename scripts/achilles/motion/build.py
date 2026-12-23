"""Isolated Achilles build on the frozen R43 tree. Run under heavy_resource.py."""
from arms import *
from scripts.build_bomberman_motion29 import stage_workspace,inventory,digest
import re,os,subprocess,shutil,time
assert os.environ['BLITZ_HEAVY_LOCK_HELD']=='1'
R43=SOURCE.parents[1]
def delay(w):
    assert digest(w/'src/InputDelay.asm')==digest(w/'smashremix/src/InputDelay.asm')==digest(ROOT/'src/InputDelay.asm')
delay(R43)
OUT.mkdir(parents=True,exist_ok=True)
if sys.argv[1]=='stage':
    stage_workspace(R43,WORK,R43/'extra_characters/Bomberman')
    assert inventory(SOURCE)==inventory(DEST)
    print('Isolated R43')
else:
    delay(WORK)
    result=OUT/sys.argv[1]
    result.mkdir()
    before=inventory(DEST)
    receipt=json.loads((DEST/'source-manifest.json').read_bytes())
    assert receipt['files']=={k:v for k,v in before.items() if k!='source-manifest.json'}
    start=time.time()
    for label,cmd in [('append',[sys.executable,'-B','-u','character_appender.py','--single_character','Achilles']),
                      ('assemble',[os.environ['COMSPEC'],'/d','/c','call patch_extra.bat'])]:
        with (result/(label+'.log')).open('xb') as stream:
            subprocess.run(cmd,cwd=WORK,stdout=stream,stderr=subprocess.STDOUT,check=True,timeout=360)
    rom=WORK/'ssb64asm_extra.z64'
    assert rom.stat().st_mtime>=start and rom.read_bytes()[:4]==bytes.fromhex('80371240')
    text=(WORK/'output.log').read_text(errors='replace')
    assert 'Added Character: ACHILLES' in text
    id=re.search(r'^ACHILLES ID: (0x[0-9A-Fa-f]+)',text,re.M)[1]
    assert before==inventory(DEST)
    delay(WORK)
    for src,target in [(rom,rom.name),(WORK/'logfile.log','symbols.log'),(WORK/'output.log','output.log'),(WORK/'src/File.asm','File.asm')]:
        shutil.copy2(src,result/target)
    report=dict(id=id,sha256=digest(rom),inputs=before,manual_playtest=False)
    (result/'build.json').write_text(json.dumps(report,indent=2)+'\n')
    print('Achilles',id,result/rom.name,report['sha256'])
