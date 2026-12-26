"""Install supplied Achilles takes on the integrated throw revision."""
import sys
from pathlib import Path
from builder import A, OUT, ROOT, ROM, DEST, write
sys.path.insert(0,str(ROOT/'scripts/achilles/voice'))
import score,install
from tests.test_css_preview_runtime import CssRom
from tests.blitz_mips import symbols


def cues(old):
    for file in (*score.SOURCES,'config.yaml','AchillesReactions.asm'):
        old('Achilles',file)
    source=DEST/'baseline/Achilles'
    score.PARENT=install.PARENT=source
    # Exercise every planned insertion against A10's actual markers,
    # including the changed back throw, even if the recordings are absent.
    for file in score.SOURCES:
        count=sum(1 for row in score.CUES.values() if row['file']==file)
        assert score.script(file,score.NAMES).count('AchillesAudio.FGM.')==count
    folder=A/'achilles/redesign/voice/final'
    attached=DEST/'audition'
    install.DEST=attached
    (attached/'sounds').mkdir(exist_ok=True,parents=True)
    bank=install.pack(folder)
    write(OUT/'achilles-cues.json',dict(recorded=bank,missing=sorted(set(score.NAMES)-bank.keys()),
                                      gestures=score.CUES,native=score.ATTR))
    if not bank:return
    ref=A/'roster-r50/candidate'
    data=install.native(CssRom(ref/ROM),symbols(ref/'symbols.log')['Character.ACHILLES_character_struct'])
    before=(source/'AchillesReactions.asm').read_text()
    assert before==install.common(data,{})
    after=install.common(data,bank)
    if after!=before:
        yield 'Achilles','AchillesReactions.asm',after.encode()
    assert install.config({})==(source/'config.yaml').read_text()
    yield 'Achilles','config.yaml',install.config(bank).encode()
    for file in score.SOURCES:
        revised=score.script(file,bank)
        if revised!=(source/file).read_text():
            yield 'Achilles',file,revised.encode()
    for name in bank:
        path='sounds/'+name+'.aifc'
        yield 'Achilles',path,(attached/path).read_bytes()
