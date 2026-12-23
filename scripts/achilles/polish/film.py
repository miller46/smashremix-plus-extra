"""Two ticks per frame. Keep the full selection hold and two defeat loops."""
from pathlib import Path
from PIL import Image,ImageSequence
out=Path(__file__).resolve().parents[3]/'artifacts/achilles/redesign/polish'
def frame(t):return Image.open(out/'frames'/f'{t}.png').convert('RGB')
basis=Image.new('RGB',(783,357*3))
for i,t in enumerate([0,20,52]):basis.paste(frame(t),(0,i*357))
palette=basis.quantize(256)
frames=[frame(t).quantize(palette=palette,dither=Image.Dither.NONE) for t in range(0,116,2)]
frames[0].save(out/'selection.gif',save_all=True,append_images=frames[1:],
               duration=[30,30,40]*19+[30],loop=0,disposal=1,optimize=False)
img=Image.open(out/'selection.gif')
assert sum(i.info['duration'] for i in ImageSequence.Iterator(img))==1930
print(img.n_frames,'frames at game speed')
