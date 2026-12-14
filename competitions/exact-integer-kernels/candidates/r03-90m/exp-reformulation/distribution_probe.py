"""Replay deterministic distribution samples through each integer prototype.

This emits inputs plus standalone C arrays used by the native diagnostic. It
does not emulate the official scorer or reveal an official confirmation seed.
"""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('output', type=Path)
    args = p.parse_args()
    seed = 661203031
    rng = np.random.default_rng(seed)
    normal = rng.normal(0,3,200000)
    # Fresh locally chosen seed; this is exploratory data, never a held-out gate.
    typical = np.where(rng.random(len(normal)) < .8, -np.abs(normal), normal).astype(np.float32)
    # Direct exponent-stratified inputs supplement the normal sample; the exact
    # official wide exponent endpoints are not assumed here.
    magnitude = np.ldexp(rng.uniform(1,2,200000), rng.integers(-31,7,200000))
    wide = (magnitude*np.where(rng.integers(0,2,len(magnitude)),1.,-1.)).astype(np.float32)
    uniform = rng.integers(0,1 << 32,200000,dtype=np.uint32)
    blocks = [typical.view(np.uint32),wide.view(np.uint32),uniform]
    words = np.concatenate(blocks)
    args.output.write_bytes(words.astype('<u4').tobytes())
    result = {'seed':seed,'counts':{'typical':len(typical),'exploratory_wide':len(wide),'uniform':len(uniform)},
              'raw_words_sha256':hashlib.sha256(args.output.read_bytes()).hexdigest(),
              'raw_words_format':'little endian uint32; typical, exploratory_wide, uniform concatenated',
              'limits':['Diagnostic input sets only; not official score or held-out confirmation.']}
    Path(__file__).with_name('distribution-inputs.json').write_text(json.dumps(result,indent=2))
    print(json.dumps(result,indent=2))

if __name__ == '__main__': main()
