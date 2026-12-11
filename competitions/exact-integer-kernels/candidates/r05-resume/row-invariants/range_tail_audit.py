"""Prove which actual field the legacy exp tail's byte expression selects."""

import argparse
import json
from pathlib import Path

from build import BASE, PIN, sha


def coefficient(s, negative, last):
    # The tail code has already excluded saturation and near-subnormal
    # neighbors before reaching these expressions.
    x=last<<9
    p=23637*(x>>15)+((x>>18) if negative else 0)
    assert p<1<<32
    u=(p>>1)+(1549087090 if negative and s==15 else
              1549087890 if negative else 1549090976)
    assert u<1<<32
    return u>>(30-s)


def bounds():
    records=[]
    for neg in (False,True):
        for s in range(12,16):
            e=118+s
            first=(e<<23)|((1<<31) if neg else 0)
            last=first+0x7fffff
            if s==15:
                last=(0xc2aeac40 if neg else 0x42b17216)-1
            assert 0<last-first<1<<23
            a,b=coefficient(s,neg,0),coefficient(s,neg,last-first)
            assert a<=b
            k=(0x8000fbff-b,0x8000fbff-a) if neg else (
                0x2000fc00+a,0x2000fc00+b)
            nibble=8 if neg else 2
            assert k[0]>>28==k[1]>>28==nibble
            # ror9(k) >> 19 == 16*(k & 511) + (k >> 28)
            # Old table pointer starts at v, or two bytes before aux.
            base_offset=4 if neg else 10
            assert base_offset+nibble==12
            records.append(dict(negative=neg,input_exp=e-127,first_word_hex=f"{first:08x}",
                last_word_hex=f"{last:08x}",kfn_in=[a,b],raw_quotient_in=list(k),
                raw_high_nibble=nibble,final_byte_offset_in_row=base_offset+nibble))
    return records


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("output",type=Path)
    args=p.parse_args()
    raw=BASE.read_bytes()
    assert sha(raw)==PIN
    for invariant in (b"0x8000fbffu,0u-2977044472u,",b"0x2000fc00u,2977044472u,",
                      b"t_M >= 0xC2AEAC40u",b"t_w >= 0x42B17216u"):
        assert invariant in raw
    data={"scope":"only reachable legacy exp large normal exits, not other callers or pointer legality",
          "source_sha256":PIN,"reason":"ror9(k)>>19 == 16*(k&511)+(k>>28)",
          "records":bounds()}
    args.output.write_text(json.dumps(data,indent=2)+"\n",encoding="ascii",newline="\n")


if __name__=="__main__":
    main()
