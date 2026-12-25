"""Prepare the local roster announcer edit and the supplied Sound impact take."""
import argparse
import sys
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from smashremix_extra.audio import vadpcm


def join(first, second, length):
    weight = np.linspace(0, 1, length)
    return np.r_[first[:-length], first[-length:]*(1-weight)+second[:length]*weight, second[length:]]


def roster(name):
    path = ROOT / 'smashremix/src' / name / 'sounds/ANNOUNCER.aifc'
    samples, rate = vadpcm.decode_aifc(path.read_bytes())
    if rate != 16000:
        raise ValueError('The announcer cut uses the 16 kHz Remix bank')
    return np.array(samples, float)


def name_call():
    bowser, lucas, slippy = map(roster, ['Bowser','Lucas','Slippy'])
    # Initial B, L and short vowel. Keep the consonant gap and the existing
    # tail on the final sibilant so the name carries in the menu mix.
    first = join(bowser[:709], lucas[495:1930], 135)
    first = join(first, slippy[3350:6330], 156)
    first[-380:] *= np.linspace(1,.1,380)
    last = join(slippy[360:2060]*.89, lucas[9610:], 290)
    return np.r_[first,slippy[620:1020]*.13,last]


def impact(path):
    with wave.open(str(path),'rb') as f:
        if (f.getframerate(),f.getnchannels(),f.getsampwidth()) != (48000,2,2):
            raise ValueError('Expected the original stereo pad impact')
        x = np.frombuffer(f.readframes(f.getnframes()),'<i2').reshape(-1,2).mean(1)
    # Crop just ahead of the plastic contact and retain the leather tail.
    x=x[3800:16400].reshape(-1,3).mean(1)
    x[-320:] *= np.linspace(1,0,320)
    return x


def encode(samples, level):
    pcm = np.rint(samples*level/np.max(np.abs(samples))).astype(int)
    return vadpcm.encode(np.pad(pcm,(0,-len(pcm)%16)).tolist(),16000)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('take',type=Path)
    parser.add_argument('dest',type=Path)
    args = parser.parse_args()
    args.dest.mkdir(parents=True,exist_ok=True)
    (args.dest/'announcer.aifc').write_bytes(encode(name_call(),26900))
    (args.dest/'pads.aifc').write_bytes(encode(impact(args.take),22300))
