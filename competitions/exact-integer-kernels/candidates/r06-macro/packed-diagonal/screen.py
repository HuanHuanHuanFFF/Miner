"""Fixed natural tiles, exact bit-window obstruction and a negacyclic rival."""
from collections import Counter
from contextlib import ExitStack
from fractions import Fraction as F
import gzip
import json
from pathlib import Path
import struct
from tempfile import TemporaryDirectory

from common import HERE,t,SHA,hx,pinned,N,BASES,WARP_BITS,B,MASK


def xrat(w):
    m=w&0x7fffffff
    return F((m&0x7fffff)+2**23)*F(2)**((m>>23)-150)


def output_interval(w,binade):
    # exp(-x)^(-1) positive Taylor series; exact rational tail bound.
    x=xrat(w)
    sum_=term=F(1)
    for k in range(1,65):
        term*=x/k
        sum_+=term
    nxt=term*x/65
    upper=sum_+nxt/(1-x/66)
    mul=F(2)**(23-binade)
    return mul/upper,mul/sum_


def folded17(a,b):
    prod=a*b
    m=B*B
    return (((prod%m)-(prod//m)+(B//2))//B) % B


def width_and_veto(words):
    y0=words[0][0]
    y=[y0-u for u in words[0]]
    span=y[-1]
    tail=N-1
    assert 1<<16 <= span < (1<<17)-1 and y[2]%2==1
    assert all(3<=b-a<=4 for a,b in zip(y,y[1:]))
    # The full raw t is a 15-bit digit; the quotient must span 17 bits
    # by itself. Thus h=15,w=17, k=0. A fixed carry in cr requires |c|<=1.
    nearest=min(span,4*tail-span)
    assert nearest>(1<<WARP_BITS)-1
    binade=(y0>>23)-127
    assert all((u>>23)-127==binade for u in words[0])
    a,b=output_interval(BASES[0],binade)
    c,d=output_interval(BASES[0]+2,binade)
    l,h=a-d,b-c
    # Not close enough to any (half-)integer for EACH point to have
    # forward error <= 1/16 with any common phase and arbitrary integer main.
    assert F(53,8)<l<h<F(55,8)
    times=Counter(v-u for u,v in zip(y,y[1:]))
    endspan=words[1][0]-words[1][-1]
    assert endspan>=1<<17 and all(w>>23==words[1][0]>>23 for w in words[1])
    return {"axis":"raw offsets of negative exp; result rank is first_word-return_word",
            "span_same_binade":span,"neighbour_deltas":times,
            "necessary_h_w_fraction_bits_for_two_term_ordinary_slice":[15,17,0],
            "maximum_abs_c_under_constant_lower_carry":1,
            "s_div_4_minimum_endpoint_disagreement":nearest,
            "allowing_warp_arbitrarily_varying_max_span":(1<<WARP_BITS)-1,
            "s_not_div_4_even_offset_witness":[[0,hx(y0),0],[2,hx(words[0][2]),y[2]]],
            "integer_phase_test_two_word_forward_difference_bounds":[str(l),str(h)],
            "phase_contract":"if both points within 1/16 ULP, their difference must be <=1/8 "
               "from a 1/2-grid difference. The fixed-bias 1- or 1/2-grid fails even with an arbitrary integer main",
            "second_tile_span":endspan,"second_tile_lift_free_rank_bits_required":endspan.bit_length(),
            "scope":"contiguous window incl all integer rank variation; constant lower carry and "
                     "constant upper residue; fixed 14-bit warp span. Does NOT bound correlated cancellation "
                     "of both leaks or a varying main term that allows changing window precision."}


def new_mechanism(want):
    p0=want[0]
    y=[p0-w for w in want]
    q=3*B+1
    min_real=max_real=0
    v_max=0
    for r,d in enumerate(y):
        # Oracle gift only. No residual table or producer authorized here.
        v=d-3*r
        real=r-3*v
        assert 0<=v<1<<WARP_BITS and 0<=d<B and abs(real)<=B//2-2
        assert folded17(r+B*v,q)==d
        min_real=min(min_real,real)
        max_real=max(max_real,real)
        v_max=max(v_max,v)
    assert v_max>=1<<(WARP_BITS-1)
    collision=[]
    gain=B+16
    for v in (0,2048):
        rr=100
        x=rr+B*v
        diag=rr+16*v
        real=16*rr-v
        z=x*gain
        assert abs(real)<B//2-1 and 0<=diag<B and folded17(x,gain)==diag
        collision.append({"r":rr,"v":v,"s":1,"c":16,"packed_x":hx(x),"packed_gain":hx(gain),
                          "product_u64_hex":f"{z:016x}","low_word":hx(z&MASK),"real":real,"diag":diag})
    assert collision[0]["low_word"]==collision[1]["low_word"] and collision[0]["diag"]!=collision[1]["diag"]
    return {"kind":"fold B^2 = -1 before centered extraction; not a change to the ordinary slice",
            "B":B,"modulus":B*B+1,"fixed_positive_case_gain":[3,1],
            "gift_warp_min_max":[0,v_max],"gift_is_exact_residual_rank":True,
            "real_channel_min_max":[min_real,max_real],"same_row_low32_collision":collision,
            "max_fractional_bits_if_whole_tile_and_full_14bit_input_digit_in_u32":1,
            "table_cost_if_literal_fixed_width_random_access_warp_for_one_tile":(N*WARP_BITS+7)//8,
            "literal_8B_rows_for_five_projections_e_neg5_to_2":40*((1<<23)//N)*8}


def load():
    b=(HERE/"screen.json").read_bytes()
    doc=json.loads(b)
    for f,v in doc["sources_sha256"].items():
        assert SHA((HERE/f).read_bytes())==v
    p=(HERE/"exact-words.u32le.gz").read_bytes()
    assert SHA(p)==doc["exact_words"]["gzip_sha256"]
    q=gzip.decompress(p)
    assert SHA(q)==doc["exact_words"]["raw_sha256"]
    m=struct.unpack(f"<{2*N}I",q)
    return doc,(m[:N],m[N:]),SHA(b)


def main():
    ts=t.stamp()
    pinned()
    with TemporaryDirectory(prefix=".pd-exact-",dir=HERE) as tmp,ExitStack() as stack:
        lib=t.compile_dll(Path(tmp),t.RUNTIME/"template.c","exact")
        stack.callback(t.release,lib)
        f=t.unary(lib,"eik_exp")
        words=[[f(b+j) for j in range(N)] for b in BASES]
    a=width_and_veto(words)
    b=new_mechanism(words[0])
    raw=struct.pack(f"<{2*N}I",*words[0],*words[1])
    gz=gzip.compress(raw,mtime=0)
    (HERE/"exact-words.u32le.gz").write_bytes(gz)
    doc={"start":ts,"end":t.stamp(),"sources_sha256":{f:SHA((HERE/f).read_bytes()) for f in ("common.py","screen.py")},
         "domains":{"raw_exp_starts":list(map(hx,BASES)),"words_per_tile":N},
         "fixed_exact_c":t.HASH["template.c"],"eik_header":t.HASH["eik.h"],
         "anchoring_raw_output_words":list(map(lambda w:hx(w[0]),words)),
         "ordinary_slice_veto":a,"negacyclic":b,
         "exact_words":{"count":2*N,"raw_sha256":SHA(raw),"gzip_sha256":SHA(gz)},
         "scope":"natural exact-c words only; deterministic no fit, no scoring, Hard, confirmation or seeds"}
    (HERE/"screen.json").write_bytes((json.dumps(doc,indent=2)+"\n").encode("ascii"))
    print("ordinary",a["span_same_binade"],a["s_div_4_minimum_endpoint_disagreement"],a["s_not_div_4_even_offset_witness"],
          "second span",a["second_tile_span"],"\nnegative fold",b)


if __name__=="__main__":
    main()
