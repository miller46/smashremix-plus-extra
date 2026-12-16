"""Prove each renumbered attribute still selects its original sound and predictor."""
import hashlib
import re
import struct


def aliases(root):
    calls = re.findall(r'^\s*add_sound\(\.\./build/extra_characters/([^,]+),',
                       (root/'src/FGM.asm').read_text(), re.M)
    start = calls.index('Bomberman/sounds/announcer')
    return {0x609+i-start: name for i, name in enumerate(calls)}


def sample(rom, fgm):
    """Follow the FGM and SFX script offsets to the native control and sample banks."""
    def word(at):
        return struct.unpack_from('>I', rom.data, at)[0]

    fmap, smap, ctl, raw = [word(at) for at in (0x3D798, 0x3D790, 0x3D750, 0x3D754)]
    count = struct.unpack_from('>H', rom.data, word(0x3D768)+2)[0]
    delta = (((count+1)*8+15) & 0xFFF0)-0x35C0
    script = rom.block(0x80076D50+delta+word(fmap+4*(fgm+1)), 17)
    sfx = ((script[3] & 127)<<8) | script[4]
    art = rom.block(0x80073F80+delta+word(smap+4*(sfx+1)), 13)
    if script[:3].hex() != 'de00d1' or art[0] != 0x60:
        raise ValueError(f'Unexpected sound mapping at {fgm:#x}')
    index = ((art[1] & 127)<<8) | art[2]
    desc = 0x8004D9F0+rom.word(0x8004D9F0+word(ctl+0x28+index*4)+8)
    off, size, flags, loop, book, _ = struct.unpack('>6I', rom.block(desc, 24))
    payload = rom.data[raw+off:raw+off+size]
    if not size or len(payload) != size:
        raise ValueError('Missing audio frames')
    return hashlib.sha256(script[5:]+art[3:]+payload+rom.block(0x8004D9F0+book, 136)).hexdigest()


def verify(old, new, before, after, labels, old_files, files, affected):
    old_names, new_names = aliases(before), aliases(after)
    if new_names.pop(0x60D) != 'Bomberman/sounds/hero_victory_119' or any(
            new_names.get(key+(key >= 0x60D)) != name for key,name in old_names.items()):
        raise ValueError('Unexpected change in the appended sound order')
    actors = {new.word(addr): key.split('.')[1].removesuffix('_character_struct')
              for key,addr in labels.items() if re.fullmatch(r'Character\.\w+_character_struct', key)}
    if len(affected) != 14 or not affected <= actors.keys():
        raise ValueError('Expected only the 14 later fighter Main files with sound attributes')
    report = {}
    for fid in sorted(affected):
        actor = actors[fid]
        original = (before/'extra_characters'/actor/'main.bin').read_bytes()
        # Same attribute signature as the appender's get_attrib_offset.
        base = original.rfind(bytes.fromhex('00640064'))-228
        if base < 0:
            raise ValueError('Missing attributes in '+actor)
        expected = bytearray(old_files[fid].extract('data'))
        changes = []
        for field in (0xB4, 0xB6, 0xB8, 0xBA, 0xBC, 0xBE, 0xC0, 0xE8):
            key = struct.unpack_from('>H', expected, base+field)[0]
            if key < 0x60D or key not in old_names:
                continue
            name = old_names[key]
            h = sample(old, key)
            if name.split('/')[0].upper() != actor or h != sample(new, key+1):
                raise ValueError(f'Changed voice in {actor} at {field:#x}: {name}')
            changes.append(dict(field=hex(field), old=hex(key), new=hex(key+1), sound=name, digest=h))
            struct.pack_into('>H', expected, base+field, key+1)
        if not changes or expected != files[fid].extract('data'):
            raise ValueError(f'Unexpected non-sound change to {actor}')
        report[actor] = changes
    return report
