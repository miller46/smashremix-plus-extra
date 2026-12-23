"""Encode all eight takes from the local review player at half speed."""
from pathlib import Path
from PIL import Image,ImageSequence
out=Path(__file__).resolve().parents[3]/'artifacts/achilles/redesign/ground'
frames=[Image.open(out/'film'/f'{i}.png').convert('RGB') for i in range(180)]
frames[0].save(out/'attacks.gif',save_all=True,append_images=frames[1:],
               duration=[30,30,40]*60,loop=0,disposal=1)
img=Image.open(out/'attacks.gif')
assert img.n_frames==180 and sum(f.info['duration'] for f in ImageSequence.Iterator(img))==6000
