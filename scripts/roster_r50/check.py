"""R50 qualification on the local reference machine, using prior comparison captures."""
from builder import *
from contact_r49 import build as contact
import time

b.DEST=contact.DEST=DEST
b.OUT=contact.OUT=OUT
b.W=contact.W=W
b.RELEASE=RELEASE
b.sources=sources
import verify_roster_r45 as checks


def check(key):
    adapt(contact,'verify',{'==131':'==132',
        "b.inventory(DEST/'matched'/name)":"b.inventory(OLD/'matched'/name)",
        "check.PKG=DEST/":"check.PKG=OLD/",
        '"DEST/\'matched\'/name"':'"MATCHED/name"',
        'checks.sources=matched':'checks.sources=b.sources'})
    checks.MATCHED=OLD/'matched'
    checks.OLD=OLD
    contact.OLD=OLD
    if key=='tests':
        # Keep the historical test environment except for the table-boundary
        # fix. R50 has no null padding between the list and the next pointer.
        checks.entry=HERE/'regressions.py'
        adapt(checks,'tests',{"['-m','unittest',*REGRESSIONS":"[entry, str(FROZEN), *REGRESSIONS"})
    elif key=='landing':
        adapt(contact,'landing',{'changes={}':'''changes={}
    at=fp+8-0x80000000
    assert struct.unpack_from('>I',snapshot,at)[0]==int(read(r47/'build.json')['packages']['SUBZERO'],16)
    struct.pack_into('>I',snapshot,at,int(checks.ids['SUBZERO'],16))''','R49=current':'R50=current'})
    elif key=='queues':
        from stability_r46 import probe
        adapt(probe,'data_screen',{'for old in (88,127,128,129,130,131,255):':
            'limit=132 if fixed else 131\n    for old in (88,127,128,129,130,131,132,255):',
            '4*131':'4*limit','131 if fixed':'limit if fixed',
            'if old<131:\n            slot':'if old<limit:\n            slot',
            'if old<131:\n            assert':'if old<limit:\n            assert'})
        adapt(probe,'queue_cases',{'(0x82000000,130)]':'(0x82000000,130),(0x83000000,131)]'})
    elif key=='portraits':
        adapt(checks,key,{"        if n=='Rodman':\n            assert ref==0x1078\n            continue\n":'',
            '==28':'==30','0x30208,':'0x30208,0x2e090,0x2f148,',
            'ref<0x312c0':'ref<0x312c0 and ref not in (0x2e090,0x2f148,0x2e8f0,0x2f9a8)',
            "bonus_chars'],39":"bonus_chars'],40",'==39':'==40'})
    elif key=='payloads':
        checks.REVISIONS=checks.REVISIONS|revisions
        adapt(checks,key,{"'0x80','0x81','0x82'":"'0x81','0x82','0x83'"})
    elif key in ('dispatch','heap'):
        if key=='dispatch':
            import audit_grab_wait as audit
            adapt(audit,'fixture',{'    cpu.map(OBJ, bytes(0x8000))':"""    stalled = labels['GyaradosSpecials.stalled']
    cpu.map(stalled, image.block(stalled, 16))
    cpu.map(OBJ, bytes(0x8000))"""})
        adapt(checks,key,{'==131':'==132'})
    elif key=='tag':
        adapt(checks,key,{'[[c],[128],[129],[130]]':'[[c],[128],[129],[130]], [[131],[129],[130],[128]], [[int(ids[n],16),v] for n,v in zip(("GYARADOS","RODMAN","ZANGIEF","MISES"),(k,c,d,g))]'})
    contact.verify([key])


def suite(keys):
    sha=read(OUT/'build.json')['rom_sha256']
    failures=[]
    for key in keys:
        marker=OUT/(key+'.ok')
        if marker.exists() and marker.read_text()==sha: continue
        print(time.ctime(),key,flush=True)
        r=subprocess.run([sys.executable,'-B','-u',__file__,key],cwd=ROOT)
        if r.returncode or not marker.exists() or marker.read_text()!=sha:
            print('FAILED',key,flush=True)
            failures.append(key)
    if failures:raise SystemExit(str(failures))


if __name__=='__main__':
    lease()
    if sys.argv[1]=='suite':
        suite(sys.argv[2:] or list(read(BASE/'qualification.json')['gates']))
    else:check(sys.argv[1])
