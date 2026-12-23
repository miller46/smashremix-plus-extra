"""Encode three paired takes from the local review player at half speed."""
from pathlib import Path
from PIL import Image,ImageSequence
out=Path(__file__).resolve().parents[3]/'artifacts/achilles/redesign/throws'
frames=[Image.open(out/'film'/f'{i}.png').convert('RGB') for i in range(117)]
frames[0].save(out/'throws.gif',save_all=True,append_images=frames[1:],
               duration=[30,30,40]*39,loop=0,disposal=1)
img=Image.open(out/'throws.gif')
assert img.n_frames==117 and sum(f.info['duration'] for f in ImageSequence.Iterator(img))==3900
