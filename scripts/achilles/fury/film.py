"""Two ticks per image, 30 fps. Keep one palette across the five takes."""
from pathlib import Path
from PIL import Image,ImageSequence
out=Path(__file__).resolve().parents[3]/'artifacts/achilles/redesign/fury'
def frame(t):return Image.open(out/'film'/f'{t}.png').convert('RGB')
basis=Image.new('RGB',(960,592*4))
for i,t in enumerate([12,40,132,158]):basis.paste(frame(t),(0,i*592))
palette=basis.quantize(256)
frames=[frame(t).quantize(palette=palette,dither=Image.Dither.NONE) for t in range(0,210,2)]
frames[0].save(out/'performances.gif',save_all=True,append_images=frames[1:],
               duration=[30,30,40]*35,loop=0,disposal=1,optimize=False)
img=Image.open(out/'performances.gif')
assert sum(f.info['duration'] for f in ImageSequence.Iterator(img))==3500
print(img.n_frames,'unique frames at game speed')
