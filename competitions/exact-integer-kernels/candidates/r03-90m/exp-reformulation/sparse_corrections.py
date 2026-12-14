"""Exact Elias-Fano coding of sparse +/-1 correction indices.

This measures a compact representation and verifies its reconstruction.
It does not implement constant-cost candidate membership queries.
"""
import argparse,hashlib,json,math,struct,zlib
from pathlib import Path
import numpy as np

HERE=Path(__file__).parent

def pack_fixed(values,bits):
    out=bytearray((len(values)*bits+7)//8)
    for i,v in enumerate(values):
        bit=i*bits; q=int(v)
        for j in range((bits+(bit&7)+7)//8):
            out[(bit>>3)+j] |= ((q << (bit&7)) >> (8*j)) & 255
    return out

def unpack_fixed(raw,bits,count):
    result=[]
    for i in range(count):
        bit=i*bits; first=bit>>3; width=(bits+(bit&7)+7)//8
        value=int.from_bytes(raw[first:first+width],'little')>>(bit&7)
        result.append(value&((1<<bits)-1))
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--tag',default='');p.add_argument('--degrees',default='6,7')
    args=p.parse_args()
    records=[]
    for degree in [int(x) for x in args.degrees.split(',')]:
        raw=zlib.decompress((HERE/f'canonical-{args.tag}degree{degree}.zlib').read_bytes())
        values=np.frombuffer(raw,dtype='<i4')
        indices=np.flatnonzero(values);m=len(indices);n=len(values)
        assert set(map(int,values[indices])) <= {-1,1}
        lowbits=max(0,(n//m).bit_length()-1)
        lows=pack_fixed(indices&((1<<lowbits)-1),lowbits)
        highsize=((n-1)>>lowbits)+m+1
        highs=bytearray((highsize+7)//8)
        for i,pos in enumerate(indices):
            bit=(int(pos)>>lowbits)+i;highs[bit>>3]|=1<<(bit&7)
        signs=pack_fixed(values[indices]>0,1)
        payload=struct.pack('<4sIIB3x',b'EFE1',n,m,lowbits)+lows+highs+signs
        target=HERE/f'canonical-{args.tag}degree{degree}-exceptions.ef'
        target.write_bytes(payload)
        decoded_lows=unpack_fixed(lows,lowbits,m)
        decoded_indices=[]
        for bytepos,byte in enumerate(highs):
            for j in range(8):
                if byte&(1<<j):
                    i=len(decoded_indices)
                    decoded_indices.append(((bytepos*8+j-i)<<lowbits)|decoded_lows[i])
        decoded_signs=unpack_fixed(signs,1,m)
        assert np.array_equal(np.asarray(decoded_indices),indices)
        assert np.array_equal(np.asarray(decoded_signs)*2-1,values[indices])
        record={'degree':degree,'words':n,'exceptions':m,'low_bits_per_index':lowbits,
                'file_bytes':len(payload),'sha256':hashlib.sha256(payload).hexdigest(),
                'reconstruction':'PASS','header_bytes':16,'index_low_bytes':len(lows),
                'index_high_bytes':len(highs),'sign_bytes':len(signs)}
        records.append(record);print(json.dumps(record))
    report={'records':records,'limits':[
        'Storage only: a lookup needs predecessor/select plus exact membership and sign extraction.',
        'Oracle binade and binary64 polynomial from canonical_correction.py remain unimplemented in legal integer C.',
        'Degree 7 requires seven Horner products before correction lookup; this is not a fivefold candidate.',
        'Only exp for negative inputs -4<x<=-1 is represented.']}
    (HERE/f'sparse-{args.tag}correction-results.json').write_text(json.dumps(report,indent=2))

if __name__=='__main__':main()
