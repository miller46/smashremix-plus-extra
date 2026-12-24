"""Hidden parents of the two backward jumps. The other prefixes drive stage travel."""
from functools import lru_cache

from seed import BASE
from scripts.subzero.rotation_cubic_v1 import FT, BITS


@lru_cache(None)
def root_values(slot, count):
    assert slot in ('JUMP_B', 'AIR_JUMP_B')
    program = (BASE/'roots'/(slot+'.bin')).read_bytes()
    frames = FT.simulate16(program, 0, count)[0]
    assert len(frames) == count
    return [[frame.get(bit, 0 if bit < 7 else 1) for bit in BITS] for frame in frames]
