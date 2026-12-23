"""Encode the three native takes from playback.cjs at half speed."""
from pathlib import Path
from PIL import Image

out=Path(__file__).resolve().parents[3]/'artifacts/achilles/redesign/specials'
frames=[Image.open(out/'film'/f'{i}.png').convert('RGB') for i in range(180)]
frames[0].save(out/'specials.gif',save_all=True,append_images=frames[1:],
               duration=[30,30,40]*60,loop=0,disposal=1)
