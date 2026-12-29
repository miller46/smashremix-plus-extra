"""Fast source-package checks. Candidate verification also probes the assembled ROM."""
import hashlib
import json
import re
import struct
from pathlib import Path
import unittest

from PIL import Image
import yaml

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / 'extra_characters' / 'Hulk'


def read(name):
    return json.loads((PKG / name).read_bytes())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class HulkPackageTests(unittest.TestCase):
    def test_matched_artifacts(self):
        manifest = read('manifest.json')
        self.assertEqual(manifest['library'], digest(PKG.parent / '_BaseHuman' / 'motions.blend'))
        for k in ('hulk.blend', 'bindings.json', 'profile.json', 'source.json',
                  'main.bin', 'character.bin', 'main.asm', 'moves_data.asm', 'grabs_data.asm'):
            self.assertIn(k, manifest['files'])
        for rel, expected in manifest['files'].items():
            with self.subTest(path=rel):
                self.assertEqual(digest(PKG / rel), expected)
        for name in ('HulkSky.asm', 'HulkSpecial.asm'):
            self.assertEqual(digest(ROOT / 'scripts' / 'hulk' / name), digest(PKG / name))

    def test_actions(self):
        clips = read('animation_sources.json')
        bindings = read('bindings.json')
        self.assertEqual(set(bindings), set(clips))
        self.assertEqual(set(clips), {p.stem for p in (PKG / 'animations').glob('*.bin')})
        self.assertTrue({'NSP_GROUND', 'NSP_AIR', 'DSP_GROUND', 'DSP_AIR', 'USP_GROUND', 'USP_AIR',
                         'FALL_SPECIAL', 'LANDING_SPECIAL', 'GRAB_PULL', 'MENU_SELECTED'} <= set(clips))
        self.assertEqual(len(clips), 62)
        for k, clip in clips.items():
            with self.subTest(action=k):
                self.assertEqual(bindings[k], dict(action='HULK_' + k, loop=clip['loop']))
                self.assertEqual(clip['sha256'], digest(PKG / 'animations' / (k + '.bin')))
                m = clip['markers']
                for tick in m.values():
                    self.assertTrue(0 <= tick <= clip['duration_ticks'])
                if 'HIT_ON' in m:
                    self.assertLess(m['HIT_ON'], m['HIT_OFF'])
        self.assertEqual(clips['THROW_F']['markers']['RELEASE'], 16)
        self.assertEqual(clips['THROW_B']['markers']['RELEASE'], 18)

    def test_menu_and_sound(self):
        cfg = yaml.safe_load((PKG / 'config.yaml').read_text())
        self.assertEqual(cfg['num_costumes'], 4)
        confirm = cfg['definitions']['select_pose']
        menu = (PKG / 'menus_data.asm').read_text()
        self.assertIn('HULK,0,File.HULK_ANIM_MENU_WAIT,', menu)
        self.assertIn(f'HULK,{confirm},File.HULK_ANIM_MENU_SELECTED,', menu)
        for name, size in [('portrait', (32,32)), ('portrait_flash', (32,32)), ('hud', (30,20)),
                           *[('stock_icon_' + str(i), (8,10)) for i in range(4)]]:
            with Image.open(PKG / (name + '.png')) as im:
                self.assertEqual(im.size, size)
                self.assertTrue(im.getbbox())
        sounds = read('audio.json')
        self.assertEqual(set(cfg['sounds'].values()), set(sounds))
        self.assertEqual(cfg['sounds'][cfg['announcer_fgm']], 'announcer')
        for name, audio in sounds.items():
            self.assertEqual(audio['sha256'], digest(PKG / 'sounds' / (name + '.aifc')))

    def test_thunderclap_timing(self):
        from smashremix_extra.audio.vadpcm import decode_aifc
        pcm,rate=decode_aifc((PKG/'sounds/clap.aifc').read_bytes())
        self.assertEqual(rate,16000)
        self.assertLess(next(i for i,s in enumerate(pcm) if abs(s)>3000),rate//100)
        self.assertLess(max(map(abs,pcm)),32767)
        text=(PKG/'moves_data.asm').read_text()
        for k,damage in [('NSP_GROUND',16),('NSP_AIR',14)]:
            m=read('animation_sources.json')[k]['markers']
            self.assertEqual(m,dict(CALL=4,CONTACT=16,HIT_ON=16,HIT_OFF=21,CLOSE=34,END=44))
            lines=text.split(k.lower()+':',1)[1].split('Moveset.END()',1)[0].splitlines()
            tick=0
            cues=[]
            for line in lines:
                wait=re.search(r'Moveset.WAIT\((\d+)\)',line)
                if wait:
                    tick+=int(wait[1])
                elif 'Moveset.HITBOX(' in line:
                    self.assertEqual((tick,int(line.split(',')[9])),(m['CONTACT'],damage))
                elif 'Hulk.FGM.' in line or 'SET_FLAG' in line or '58000000' in line:
                    cues.append((tick,line.strip()))
            self.assertEqual(cues,[(4,'Moveset.SET_FLAG(1)'),(4,'Moveset.VOICE_2(Hulk.FGM.EFFORT)'),
                                   (16,'Moveset.SFX(Hulk.FGM.CLAP)'),(34,'dw 0x58000000')])

    def test_clap_mesh(self):
        from scripts.hulk.clap import lettering
        from scripts.blitz_humanoid.profile import chain,target
        blob=(PKG/'character.bin').read_bytes()
        tile=lettering()
        self.assertEqual(blob.count(tile['rgba16']),1)
        main=(PKG/'main.bin').read_bytes()
        profile=read('profile.json')
        base=profile['engine']['attribute_offset']
        header=target(main,base+0x348)
        self.assertEqual(blob[header:header+4],b'HLK1')
        links=set(chain(blob,4))
        self.assertIn(header+28,links)
        start=target(blob,header+28)
        self.assertTrue(set(range(start,start+36,4))<=links)
        rows=[[target(blob,start+i*12+j*4) for j in range(3)] for i in range(3)]
        self.assertEqual(struct.unpack_from('>I',blob,rows[0][0])[0],0xdf000000)
        self.assertEqual(len(set(r[0] for r in rows)),3)
        self.assertEqual(rows[1][1:],rows[2][1:])
        for j in (1,2):
            self.assertNotEqual(rows[0][j],rows[1][j])


if __name__ == '__main__':
    unittest.main()
