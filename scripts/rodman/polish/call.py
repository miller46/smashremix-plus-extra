"""Decode only the two speech samples selected by Hangtime US player call 471."""
from pathlib import Path
import hashlib,struct,wave,os
import numpy as np
from smashremix_extra.audio import vadpcm
from scripts.blitz.finish_audio import encode

CART=Path.home()/'Desktop/everdrive_backup_08_14_2026/games/NBA Hangtime (USA).z64'
DIGEST='6e1304d5bf8922a652f4063f9d26120ac8c3e9af2a5f8a4f4bc733cf003edf83'

def decode(cart,patch,expected):
    # SN64 patch -> instrument -> sample. Signed ADPCM deltas, 8 predictors, order two.
    instrument=struct.unpack_from('>H',cart,0xe3eaa+patch*4)[0]
    sample=struct.unpack_from('>H',cart,0xe500c+instrument*20+14)[0]
    assert sample==expected
    offset,length,_,tune,*_=struct.unpack_from('>IIiiii',cart,0xe9fe8+sample*24)
    assert tune==-2036 and length%9==0
    raw=cart[0x14d040+offset:0x14d040+offset+length]
    book=0xeffd8+sample*264
    assert struct.unpack_from('>II',cart,book)==(2,8)
    table=[[struct.unpack_from('>8h',cart,book+8+k*32+j*16) for j in range(2)] for k in range(8)]
    coeff=vadpcm._build_coef_table(2,8,table)
    pcm=[0,0]
    for j in range(0,length,9):
        header=raw[j]
        vec=coeff[header&15]
        for i in (1,5):
            x=pcm[-2:]+[(((a>>shift&15)^8)-8)<<(header>>4) for a in raw[j+i:j+i+4] for shift in (4,0)]
            pcm.extend(vadpcm._inner_product(10,row,x) for row in vec)
    return np.asarray(pcm[2:],float)

def render():
    b=Path(os.getenv('HANGTIME_US',str(CART))).read_bytes()
    assert hashlib.sha256(b).hexdigest()==DIGEST
    assert b[0xe3e70:0xe3e74]==b'SN64' and b[0x131ed0:0x131ed4]==b'SSEQ'
    voices,length,offset,_=struct.unpack_from('>IIII',b,0x131ef0+471*16)
    seq=b[0x137ce0+offset:0x137ce0+offset+length]
    assert voices==0x20000
    tracks=[seq[:44],seq[44:]]
    a,z=[decode(b,int.from_bytes(tr[:4],'big'),i) for i,tr in zip([783,784],tracks)]
    ppq,bpm=struct.unpack_from('>HH',seq,10)
    assert (ppq,bpm)==(192,200)
    assert tracks[0][34:37]==bytes([1,17,60]) and tracks[1][34:38]==bytes([130,51,17,60])
    # The 8 kHz voice pair overlaps very briefly. Mix at native note-on spacing.
    second=round(((2*128+51)-1)*60*8000/(bpm*ppq))
    samples=np.zeros(second+len(z))
    samples[:len(a)]+=a
    samples[second:]+=z
    samples[:14]*=np.linspace(0,1,14)
    samples[-35:]*=np.linspace(1,0,35)
    audio=np.interp(np.arange(0,len(samples),.5),np.arange(len(samples)),samples)
    return encode(np.pad(audio,(120,720)),27000)

def install(pkg,verify=False):
    dest=pkg/'sounds/announcer.aifc'
    if not verify:dest.write_bytes(render())
    samples,sr=vadpcm.decode_aifc(dest.read_bytes())
    with wave.open(str(pkg.parent/'announcer.wav'),'wb') as f:
        f.setparams((1,2,sr,0,'NONE',''))
        f.writeframes(np.array(samples,'<i2').tobytes())
