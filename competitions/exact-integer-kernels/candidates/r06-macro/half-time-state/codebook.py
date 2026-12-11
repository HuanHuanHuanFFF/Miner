"""Can one fixed three-bit tag select one endpoint per projection, without sorting?"""

from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
import json
from pathlib import Path
from time import monotonic

from screen import HERE, NAMES, WORK, arg, exp_minus, grid_box, output_cell
from screen import q_ordered, sha, step_box, tie_free, words


def allowed(active, label):
    return sum(1<<i for i in range(32) if i&active==label)


def extract(w,e):
    qref,y=tie_free(e)
    chart=int(e[0]>WORK//2)
    m,s=grid_box(e,chart,26)
    lo,hi=q_ordered(m,s,chart)
    left,right=words(*lo,1),words(*hi,-1)
    active=above=0
    events={}
    for i,(x,z,v) in enumerate(zip(left,right,y,strict=True)):
        assert abs(x-z)<=1 and v in (x,z)
        if x==z:
            continue
        q=F(*output_cell(i,x)[1])
        assert F(*lo)<q<F(*hi)
        events[q]=events.get(q,0)|(1<<i)
        active |= 1<<i
        if z==v:
            above |= 1<<i
    full=[0]
    for q in sorted(events):
        full.append(full[-1]|events[q])
    assert full[-1]==active and above in full
    v0,v1=e if not chart else (WORK-e[1],WORK-e[0])
    a,b=(v<< (s+3) for v in (v0,v1))
    assert a//WORK==b//WORK
    sub=(a//WORK)&7
    return (chart,25-s,sub),active,above,full,left,right,y


def minimum(requirements):
    initial=sorted(set(requirements),key=lambda z:(z.bit_count(),z))
    reduced=[]
    for s in initial:
        if not any(z&s==z for z in reduced):
            reduced.append(s)
    assert all(s for s in reduced)
    columns=tuple(sum(1<<i for i,r in enumerate(reduced) if r>>j&1) for j in range(32))

    @lru_cache(None)
    def sol(state,k):
        if not state:
            return ()
        if not k:
            return None
        # A disjoint subset of the residual requirements needs as many
        # independent labels; greedy is a safe pruning bound, not a solution.
        blocked,n=0,0
        for j,r in enumerate(reduced):
            if state>>j&1 and not (blocked&r):
                blocked|=r
                n+=1
                if n>k:
                    return None
        r=reduced[(state&-state).bit_length()-1]
        choices=sorted((i for i in range(32) if r>>i&1),
                       key=lambda j:(-(columns[j]&state).bit_count(),j))
        # Every solution must take a label covering this residual requirement.
        seen=set()
        for j in choices:
            down=state&~columns[j]
            if down in seen:
                continue
            seen.add(down)
            z=sol(down,k-1)
            if z is not None:
                return (j,*z)
        return None

    for k in range(1,33):
        found=sol((1<<len(reduced))-1,k)
        if found is not None:
            assert len(found)==len(set(found))==k
            bits=sum(1<<j for j in found)
            assert all(bits&s for s in initial)
            return {"minimum_labels":k,"labels_as_5_bit_endpoint_choices":list(found),
                    "distinct_constraints":len(initial),"nondominated":len(reduced),
                    "search_states":sol.cache_info().currsize}
    raise AssertionError("all 32 directions always suffice")


def main():
    t=monotonic()
    raw=(HERE/"screen.json").read_bytes()
    scr=json.loads(raw)
    screen_hash=sha((HERE/"screen.py").read_bytes())
    assert scr["script_sha256"]==screen_hash
    actual,whole,phase,cards={},{},{},Counter()
    opposite={}
    count=0
    for r in scr["tiles"]:
        w0=int(r["base"],16)
        e=exp_minus(arg(w0)/2)
        step=exp_minus((arg(w0+1)-arg(w0))/2)
        for w in range(w0,w0+r["count"]):
            key,act,tag,full,left,right,y=extract(w,e)
            w0s=f"{w:08x}"
            cards[act.bit_count()]+=1
            actual.setdefault((act,tag),w0s)
            for code in full:
                whole.setdefault((act,code),w0s)
            for i in range(5):
                if act>>i&1:
                    # Free metadata: common chart/state/input binade and the
                    # requested output binade are also the same in the pair.
                    k=(*key,w>>23,y[i]>>23,i)
                    q=phase.setdefault(k,{})
                    side=tag>>i&1
                    if side not in q:
                        q[side]=(w0s,left[i],right[i],y[i])
                        if len(q)==2 and not opposite:
                            opposite={"key":list(k),"projection":NAMES[i],
                                      "columns":["zword","lo_limit_word","hi_limit_word","correct_word"],
                                      "witness":[[a,*[f"{v:08x}" for v in vs]] for a,*vs in (q[0],q[1])]}
            count+=1
            e=step_box(e,step)
    assert count==scr["words"]
    o={"words":count,"active_projection_histogram":dict(cards),
       "actual_natural_flags":minimum(allowed(a,l) for a,l in actual),
       "all_internal_cut_cells_on_visited_packets":minimum(allowed(a,l) for a,l in whole),
       "fraction_only_three_bit_subcell_veto":opposite,
       "natural_partial_flag_witnesses":[[a,l,w] for (a,l),w in sorted(actual.items())],
       "all_cut_cells_partial_flag_witnesses":[[a,l,w] for (a,l),w in sorted(whole.items())],
       "screen_receipt_sha256":sha(raw),"screen_source_sha256":screen_hash,
       "driver_sha256":sha(Path(__file__).read_bytes()),
       "scope":"Whole-cell constraints use exact attainable left/right patterns at visited p26 packets. A solution in this set is not a full central encoder.",
       "wall_seconds":round(monotonic()-t,3)}
    (HERE/"codebook.json").write_bytes((json.dumps(o,indent=2)+"\n").encode("ascii"))
    print(o["active_projection_histogram"],o["actual_natural_flags"],o["all_internal_cut_cells_on_visited_packets"])
    print(opposite)


if __name__=="__main__":
    main()
