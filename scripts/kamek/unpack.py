"""Recover the supplied DS inputs from the matched Blender scene in a fresh checkout."""
import bpy, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from body import PKG, SRC, lease
lease()
bpy.ops.wm.open_mainfile(filepath=str(PKG/'kamek.blend'),load_ui=False)
SRC.mkdir(exist_ok=True,parents=True)
for name in ('kamek.obj','kamek.mtl'):
    path=SRC/name
    text=bpy.data.texts[name].as_string()
    if path.exists():
        assert path.read_text().rstrip()==text.rstrip(),name
    else:
        path.write_text(text,encoding='utf8')
for name in ('kamek_body.png','kamek_glass.png'):
    path=SRC/name
    pixels=bytes(bpy.data.images[name].packed_file.data)
    if path.exists():
        assert path.read_bytes()==pixels,name
    else:
        path.write_bytes(pixels)
print('Checked four source assets in',SRC)
