"""Replay every pair in the witness set with vectorized shifts and re-read ranks."""

import gzip
from itertools import combinations
import json
import math
from pathlib import Path
import struct
from zipfile import ZipFile

import numpy as np

from screen import HERE, W, check_python, cyc, p, save, sha

ARCHIVE = HERE.parents[1]/"r05-resume/measurement/artifact-48755072668.zip"
ARCHIVE_SHA = "23fca8599904704734047723a341e658d65b3854d9b1a923ad7e14457e43c1df"
REF = "88617bb49e36a06cabd7d84ce6fe504ee337f8f41ad7c55bc72f696db94060c3"


def main():
    path=HERE/"screen.json"
    r=json.loads(path.read_bytes())
    z=(HERE/"witness-ranks.bin.gz").read_bytes()
    raw=gzip.decompress(z)
    assert cyc.sha(raw)==r["raw_uncompressed_sha256"] and cyc.sha(z)==r["raw_sha256"]
    assert r["tile_words"]==W and r["matcher_source_sha256"]==sha(HERE/"scan.c")
    groups=[]
    pos=0
    checked_grid=set(cyc.words(W,2))
    with cyc.build() as (oracle,compiler):
        out=np.empty(W,dtype="<u4")
        assert compiler["template_sha256"]==r["native"]["template_sha256"]
        for (f,e,w,h) in r["witnesses"]:
            w=int(w,16)
            assert (f,e,w) in checked_grid
            assert (f,e+127,w)==struct.unpack_from("<III",raw,pos)
            d=raw[pos+12:pos+12+W*4]
            assert cyc.sha(d)==h
            oracle(f,w,W,p(out))
            assert out.tobytes()==d
            groups.append(np.frombuffer(d,dtype="<u4"))
            pos+=12+W*4
    assert pos==len(raw)
    n=0
    for a,b in combinations(groups,2):
        assert check_python(a,b)==0
        n+=1

    assert sha(ARCHIVE)==ARCHIVE_SHA
    with ZipFile(ARCHIVE) as z:
        b=json.loads(z.read("compare.json"))["champions"][REF]["bytes"]
    size_lb=len(groups)*W//8
    assert size_lb==r["literal_dictionary_bytes_with_one_bit_per_slot"]
    relative=(1+size_lb/65536)**.5 / math.prod((1+b[k]/65536)**.25 for k in ("rv32im","thumbv6m"))
    r0={"status":"PASS","scope":"independent vectorized all-shifts audit of the recorded necessary condition; no runtime candidate",
        "screen_sha256":sha(path),"witness_gzip_sha256":r["raw_sha256"],
        "compiled_oracle_exact_rank_replay":len(groups)*W,
        "all_witness_pairs_crosschecked":n,
        "phase_sign_direction_combinations_per_pair":4*W,
        "cyclic_rank_helper_sha256":sha(HERE.parent/"cyclic-rank/screen.py"),
        "conditional_size_factor_vs_50_before_any_other_bytes":relative,
        "required_instruction_part_factor_at_10pct_projected_improvement":.9/relative,
        "required_typical_and_wide_factor_if_hard_and_uniform_and_tail_fixed":(.9/relative)**(1/.85),
        "baseline_aggregate_archive_sha256":ARCHIVE_SHA,"baseline_bytes":b}
    save("audit.json",r0)
    print(r0)


if __name__=="__main__":
    main()
