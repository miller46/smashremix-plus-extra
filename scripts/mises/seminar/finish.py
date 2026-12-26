"""Assemble exactly one isolated candidate from the user's original source scene."""
from stage import *
from install import bind,emit
from call import name
from review import actors,render,view,read,Image

def art(pkg):
    pair=actors(pkg)
    portrait,stock=render(pair,[view('IDLE0',-14,1,128,128,369,.515,-18),view('MENU_WAIT0',-10,1,64,80,313,.42,-19)],2)
    canvas=Image.new('RGB',(128,128),'#7e1526')
    canvas.paste(portrait,mask=portrait)
    canvas.resize((32,32),Image.Resampling.LANCZOS).save(pkg/'portrait.png')
    # Eight by ten, palette shared by every port.
    glyph=['..wwww..','.wffffw.','wsffffsw','wbbffbbw','fwbffbwf','sfseesfs','.fwwwwf.','..sffs..','.nwrrwn.','nnnrrnnn']
    colors=dict(w='fffae0',f='f1b07c',e='ffcf92',s='b76140',b='29182b',n='283a57',r='bc2138')
    icon=Image.new('RGBA',(8,10))
    for y,row in enumerate(glyph):
        for x,p in enumerate(row):
            if p!='.':icon.putpixel((x,y),(*bytes.fromhex(colors[p]),255))
    icon.save(pkg/'stock_icon_0.png')

def finish(out):
    pkg=out/'Mises'
    manifest=pkg/'export-manifest.json'
    if not manifest.exists() or not (out/'body').exists():author(out,'author')
    if read(manifest).get('source')!=sha(pkg/'mises.blend'):
        raise RuntimeError('Scene differs from export. Preserve it and start a fresh candidate.')
    author(out,'verify')
    name(pkg)
    bind(pkg)
    art(pkg)
    for file in ('signature-contract.json','signature-source.json'):
        if (pkg/file).exists():(pkg/file).rename(out/file)
    data=read(HOME/'prior/source-provenance.json')
    write(pkg/'source-provenance.json',dict(edition='Seminar',adapted_from='extra_characters/Mises/mises.blend',
        original_scene_sha256=sha(HOME/'prior/mises.blend'),first_edition=data,
        sounds={'announcer':'Phonemes cut from local Mewtwo, Peach, Bowser and Lucas calls',
                'slam':'Original book impact generated with Sound, mono 16 kHz VADPCM'}))
    emit(pkg/'README.md',"""# Ludwig von Mises · Seminar edition

Use this entire directory in the Mises slot. The editable scene, native 26-joint profile,
action bindings, main and character resources, clips, sounds and combat tables travel together.
See the repository's docs/mises-seminar.md and scripts/mises/seminar for the workflow.
The older signature pipeline targets the first edition only.
""")
    build(out)
if __name__=='__main__':
    assert os.environ.get('BLITZ_HEAVY_LOCK_HELD')=='1' and re.fullmatch('L[0-9]+[a-z]?',sys.argv[1])
    finish(HOME/sys.argv[1])
