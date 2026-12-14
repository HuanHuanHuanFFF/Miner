"""Measure fixed-block dictionary storage on complete, contiguous parent output ranges."""

from collections import Counter
import ctypes
import json
import math
from pathlib import Path
import sys
import zlib

import numpy as np


FIRST_WORD = 0x3f000000
END_WORD = 0x40000000
CHUNK_WORDS = 1 << 20
BLOCK_WORDS = (16, 32, 64, 128, 256)


def cost(counter, length):
    blocks = sum(counter.values())
    unique = len(counter)
    entropy_bits = sum(n * math.log2(blocks / n) for n in counter.values())
    fixed_index_bits = (unique - 1).bit_length()
    return {
        'block_words': length,
        'blocks': blocks,
        'unique_blocks': unique,
        'fixed_width_index_bytes_only': (blocks * fixed_index_bits + 7) // 8,
        'zero_order_entropy_bytes_only': math.ceil(entropy_bits / 8),
        'one_bit_per_delta_dictionary_bytes': (unique * length + 7) // 8,
        'four_byte_prefix_per_block_bytes': blocks * 4,
    }


def run(oracle, kind):
    result = np.empty(CHUNK_WORDS + 1, dtype=np.uint32)
    sink = result.ctypes.data_as(ctypes.POINTER(ctypes.c_uint32))
    counters = {length: Counter() for length in BLOCK_WORDS}
    compressor = zlib.compressobj(level=6)
    stream_bytes = 0
    maximum_delta = 0
    inputs = 0
    for start in range(FIRST_WORD, END_WORD, CHUNK_WORDS):
        count = min(CHUNK_WORDS, END_WORD - start)
        oracle(kind, start, count + 1, sink)
        if np.any(result[1:count + 1] < result[:count]):
            raise ValueError('oracle sequence must be nondecreasing')
        delta = result[1:count + 1] - result[:count]
        maximum_delta = max(maximum_delta, int(delta.max()))
        if maximum_delta > 255:
            raise ValueError('deltas do not fit in one byte')
        data = delta.astype(np.uint8).tobytes()
        stream_bytes += len(compressor.compress(data))
        for length, counter in counters.items():
            counter.update(data[i:i + length] for i in range(0, len(data), length))
        inputs += count
    return {
        'words': inputs,
        'maximum_unsigned_delta': maximum_delta,
        'zlib_stream_bytes_no_random_access': stream_bytes + len(compressor.flush()),
        'blocks': [cost(counter, length) for length, counter in counters.items()],
    }


def main():
    oracle = ctypes.CDLL(str(Path(sys.argv[1]).resolve())).sequence_oracle
    oracle.argtypes = (ctypes.c_uint32, ctypes.c_uint32, ctypes.c_uint32,
                       ctypes.POINTER(ctypes.c_uint32))
    oracle.restype = None
    modes = ('sigmoid-positive', 'tanh-positive', 'exp-negative')
    print(json.dumps({name: run(oracle, kind) for kind, name in enumerate(modes)}, indent=2))


if __name__ == '__main__':
    main()
