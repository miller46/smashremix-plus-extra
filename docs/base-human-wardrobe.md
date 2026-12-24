# Base Human · W01 wardrobe

[Garment sheet](../artifacts/base-human/W01/wardrobe.png) · [All three sizes](../artifacts/base-human/W01/sizes.png) · [Accessories](../artifacts/base-human/W01/accessories.png) · [Blender](../artifacts/base-human/W01/Wardrobe-W01.blend) · [GLB](../artifacts/base-human/W01/Wardrobe-W01.glb) · [Download the set](../artifacts/base-human/W01/Wardrobe-W01.zip)

W01 covers the clothing portion of the [first seven briefs](../NEW_CHARACTERS.md#base-human--first-seven). It contains original static garments and props. No new fighters, likenesses or moves have been installed. Animated versions of the named public figures are pending relevant source material uploaded by Jack. [H04](base-human.md) remains the three-body motion test and [R44](throws-r44.md) remains the daily roster.

## Clothing direction

| Brief | Wardrobe proposal and references |
| --- | --- |
| Bob Ross | A light chambray shirt with rolled cuffs and contrasting pocket flaps, based on the [publisher's portrait](https://www.rizzoliusa.com/wp-content/uploads/2019/12/Life-Lessons-from-Bob-Ross.pdf#page=1). The palette, brush and little pine landscape are original objects. Keep the hair prominent in the brief. |
| Abraham Lincoln | A long dark frock coat with a black bow and a separate stovepipe hat. The extra length separates the coat from the other suits. [White House Historical Association](https://www.whitehousehistory.org/digital-archives/exhibits/suited-to-lead-the-lives-of-six-presidents-through-fashion/abraham-lincoln) |
| Winston Churchill | A short navy double-breasted jacket with brass-colored buttons and a spotted bow tie. [Portrait study](https://www.npg.org.uk/schools-hub/winston-churchill-by-yousuf-karsh) · [Library of Congress bow tie](https://www.loc.gov/exhibits/churchill/interactive/_html/wc0001_1a.html) |
| Mike Ditka | A navy vest with white sleeves, orange stripes and separate aviators. The stripes simplify the lettering on the [game-worn vest](https://sports.ha.com/heritage-auctions-press-releases-and-news/heritage-auctions-offers-mike-ditka-s-super-bowl-xx-sweater-vest-in-august-alongside-many-legendary-chicago-sports-treasures.s?releaseId=4530). |
| Al Capone | An ivory suit, wine tie and dark-banded fedora. The palette is a design choice to contrast with the dark suits. [WTTW Chicago archive photography](https://www.wttw.com/chicago-stories/al-capones-bloody-business/catching-capone) |
| Fred Rogers | A red cardigan with a narrow zipper and dark tie. The [Neighborhood set notes](https://misterrogers.org/articles/the-television-house/) describe the familiar sweater and sneakers. |
| Rodney Dangerfield | Jack's Hawaiian shirt suggestion led to a loose teal cut with large coral and yellow flowers. The print is original. [Photographic reference](https://www.gettyimages.ie/detail/news-photo/rodney-dangerfield-in-caddyshack-news-photo/525590996) |

I considered the [Quaternius CC0 suit](https://poly.pizza/m/mQnGoME1ez). I used the existing Base Human section geometry to preserve the shoulder and waist dimensions across the three sizes. No outside mesh or texture was imported. The three jackets share tailoring code. The flowers, buttons, pocket welts and lapels use colored triangles.

## What was checked

- Seven upper-body cuts × Core, Tall and Stout give [21 static fits](../artifacts/base-human/W01/report.json). The additional [five props](../artifacts/base-human/W01/props.json) are separate meshes. Each garment and prop passed through the model serializer in memory. Decoded display lists matched the expected rounded vertices and colors for all 21,666 triangles. No ROM data is included in the exported wardrobe.
- Compared the front and side sheets, joined raised seams to the cloth and repaired broken front stripes and pocket edges. The sleeves are spread slightly for display. The Blender scene and GLB each contain 26 objects with matching per-object triangle counts.
- Each isolated garment added 22,184–30,752 bytes to the test model. This measures uncompressed geometry, before replacing any existing clothing. Body coverage in motion, collision, final draw cost, portraits and live play are untested.

## Seven-slot preflight

The [R44 layout](../artifacts/throw-r44/candidate/sram-layout.json) records 29 extras and 126 slots. [H04](../artifacts/base-human/H04-input/H04/sram-layout.json) records three extras and 100 slots. Seven ordinary additions to R44 project to 36 extras and 133 slots. Both layouts use banked SRAM96. A combined build must check the actual footprint, save identity, ROM space, select-screen previews and four-player memory.

The [R44 build log](../artifacts/throw-r44/candidate/output.log) places NGOEMON, NCONKER, NBANJO, NPEACH and NCRASH at 0x79–0x7D. Adding seven preceding entries would move them to 0x80–0x84. [The ending music lookup](../src/BGM.asm#L1401) reads the character ID with a signed byte load before indexing its table. Confirm whether those variants can reach this code and check high IDs before promotion. No crash was reproduced. No global code changed.

## Reproduce the wardrobe

Run from the checkout root with the locked environment and Blender 5.2. Use a new output directory to preserve the W01 samples.

```powershell
.venv/Scripts/python.exe scripts/heavy_resource.py --timeout 1200 --task 'Wardrobe geometry' -- .venv/Scripts/python.exe scripts/base_human/wardrobe_study.py artifacts/base-human/W02
.venv/Scripts/python.exe scripts/heavy_resource.py --timeout 1200 --task 'Wardrobe scene' -- "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b -t 2 --factory-startup --disable-autoexec --python-exit-code 1 --python scripts/base_human/wardrobe_blend.py -- artifacts/base-human/W02
```

[Garment source](../scripts/base_human/wardrobe.py) · [Prop source](../scripts/base_human/wardrobe_props.py) · [Packing checks](../scripts/base_human/wardrobe_study.py) · [Scene export](../scripts/base_human/wardrobe_blend.py)
