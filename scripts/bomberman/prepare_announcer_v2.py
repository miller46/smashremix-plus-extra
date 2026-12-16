"""Prepare Bomberman's R17 call from the checked-in Remix announcer bank.

Run from the checkout root through scripts/heavy_resource.py. Only writes
the requested output directory. No speech synthesizer or network required.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from smashremix_extra.audio import vadpcm


RATE = 16000
# start and end are absolute, half-open PCM indices. Splice positions were
# selected by ear and refined by normalized correlation at the join.
CUTS = (
    ('Banjo/Sounds/ANNOUNCER', 'B attack', 0, 1040, 0, 1.0,
     '19c195f8385270e53dfaafd025b69d3b51d124f297e929baee46651605fb6e10'),
    ('Conker/sounds/CONKER_ANNOUNCER', 'open vowel', 1536, 3696, 432, 1.0,
     'c502244a55a0f0cec5cd77613287cc3e73e231cbcb5a8678bf8f1e85127abcfb'),
    ('1p/sounds/ROYAL_RUMBLE', 'nasal closure into B', 12371, 15376, 560, 1.0,
     '545ff661d32d3421819e4388d9a8d4604ee43e32d3caf9ac7610997f13d546ce'),
    ('Bowser/sounds/ANNOUNCER', 'unstressed er', 7125, 9280, 384, .95,
     '52f2fe67ef7593087568f4334768ba91ad4460cafb701e530e11991d7a061452'),
    ('1p/sounds/MULTIMAN', 'man', 10486, 22560, 784, 1.0,
     '3f74f553b658dc8ba86fbc7d8ec7d3c59b8c5f8c72c071dc2c36a73af5996200'),
)
TAPS = ((304, .096), (496, .080), (688, .072), (1024, .052),
        (1296, .040), (1904, .032), (2656, .016))


def digest(data):
    return hashlib.sha256(data).hexdigest()


def prepare(output):
    if os.environ.get('BLITZ_HEAVY_LOCK_HELD') != '1':
        raise ValueError('Run under scripts/heavy_resource.py')
    output.mkdir(parents=True, exist_ok=True)
    sources = []
    for clip, role, start, end, overlap, gain, expected in CUTS:
        path = Path('smashremix/src') / (clip + '.aifc')
        raw = path.read_bytes()
        if digest(raw) != expected:
            raise ValueError('Unexpected source ' + str(path))
        samples, rate = vadpcm.decode_aifc(raw)
        if rate != RATE or end > len(samples):
            raise ValueError('Unexpected source format ' + str(path))
        part = np.array(samples[start:end], dtype=float) * gain
        if overlap:
            mix = .5 - .5*np.cos(np.linspace(0, np.pi, overlap))
            y = np.r_[y[:-overlap], y[-overlap:]*(1-mix)+part[:overlap]*mix, part[overlap:]]
        else:
            y = part
        sources.append(dict(path=path.as_posix(), sha256=expected, role=role,
                            start_sample=start, end_sample_exclusive=end, gain=gain,
                            overlap_samples=overlap))
    y -= y.mean()
    voice = y.copy()
    for delay, gain in TAPS:
        voice[delay:] += y[:-delay] * gain
    voice *= 26800. / np.max(abs(voice))
    voice = voice[:16880]
    voice[:64] *= np.linspace(0, 1, 64)
    voice[-2400:] *= np.linspace(1, 0, 2400)
    pcm = np.rint(voice).astype(int).tolist()
    wav = output/'announcer.wav'
    vadpcm.write_wav(wav, pcm, RATE)
    packed = vadpcm.encode(pcm, RATE)
    dry, rate = vadpcm.decode_aifc(packed)
    if rate != RATE or len(dry) != 16880 or max(map(abs, dry)) >= 32767:
        raise ValueError('Announcer duration or peak differs')
    (output/'announcer.aifc').write_bytes(packed)
    vadpcm.write_wav(output/'announcer-decoded.wav', dry, rate)
    report = dict(schema='bomberman-announcer-remix-r17', text='Bomberman!',
                  kind='Edited voice fragments from supplied Remix announcer calls',
                  source_revision='c29554f787d68512ffda3b792682b8036435b036', sources=sources,
                  synthetic_speech=False, pitch_shift=False,
                  steps=['Decode at 16000 Hz. Keep the listed sample ranges in order with their linear gain.',
                         'Blend the start of each fragment with the preceding tail using a complementary half cosine.',
                         'Subtract the combined mean. Add the listed delayed copies of that signal.',
                         'Normalize to a peak of 26800. Keep samples 0 through 16879.',
                         'Apply linear fades over the first 64 and last 2400 samples. Round to nearest integer.',
                         'Encode mono N64 VADPCM with smashremix_extra.audio.vadpcm.encode.'],
                  early_reflections_samples_gain=TAPS, wav_sha256=digest(wav.read_bytes()),
                  encoded_sample_rate=rate, decoded_samples=len(dry), duration_seconds=len(dry)/rate,
                  decoded_peak=max(map(abs, dry)), decoded_rms=round(float(np.sqrt(np.mean(np.square(dry)))),3),
                  aifc_sha256=digest(packed), aifc_bytes=len(packed))
    (output/'announcer.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(report['aifc_sha256'], len(packed), report['decoded_peak'], report['decoded_rms'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', required=True, type=Path)
    prepare(parser.parse_args().output)
