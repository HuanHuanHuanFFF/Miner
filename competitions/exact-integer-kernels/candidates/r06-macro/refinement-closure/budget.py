"""Public #50 engineering envelope. Aggregate group statistics only, no score words."""
import ctypes as ct
import gzip
import importlib.util
import json
import math
import os
from collections import Counter
from contextlib import ExitStack
from pathlib import Path
import re
import subprocess as sp
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
SHARED = HERE.parent/"shared-forward/forward.py"
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("rc_previous_tools", SHARED)
tools = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tools)
R05 = tools.R05
PARENT = R05/"whole-cfg/repair/base-fixed.c"
REPORT = R05/"measurement/run-48762547013/eik-r03-90m-48762547013/compare.json"
FIXED_SHA = "ed40203121cb3068357f634738b4dbd3373282724d1e059cb40aa7631a9569dd"
ARCH = ("rv32im","thumbv6m")
FN = ("sigmoid","tanh")
GROUP = ("typical","wide","uniform","hard")
WEIGHT = (.55,.30,.05,.10)


def annotated(parent):
    names, tokens = {}, {}
    def tag(label):
        if label not in tokens:
            n=len(names)+1
            names[n]=label
            tokens[label]=n
        return f"rc_observation |= {1<<tokens[label]}u; "
    for fn, labels, terms in (
        ("eik_tanh_r", ("cellx_", "tws_"),
         (r"(?:return eik_exp\(w\) >> 31;|return w - \(\(P_ \+ 0x400000u\) >> 23\);)",
          r"if \(!?r->c1 == 0\)")),
        ("eik_sigmoid_r", ("scellp_","scella_","tier_","core_","s1_"),
         (r"return (?:th_sdecb_r\([^;\n]+|eik_exp\(w\) & 0x7FFFFFFFu);",)),
        ("t_eik_tanh", (),
         (r"return [^;\n]*\b(?:t_tr|t_tw_low2|t_pd_dec)\([^;\n]+;",
          r"t_z = t_exp_den\([^;\n]+;")),
        ("t_eik_sigmoid", (),
         (r"return [^;\n]*\b(?:t_drb|t_drj|t_mn|t_sr|t_nr|t_sgr|t_exp_den)\([^;\n]+;",)),
    ):
        start=parent.index(f"uint32_t {fn}(")
        end=parent.index("\n}\n",start)
        b=parent[start:end]
        for lab in labels:
            at=lab+":"
            b,n=re.subn(r"\b"+re.escape(at), at+"; "+tag(f"{fn}:{lab}"), b)
            assert n==1
        for term in terms:
            if term.startswith("if "):
                assert len(re.findall(term,b))==1
                b=re.sub(r"("+term+r"\s*\{)",lambda m:m[1]+" "+tag(fn+":rerow"),b)
            elif term.startswith("t_z"):
                # t_exp_den is not necessarily a midpoint-only path. Count it
                # as an expanded budget if directly reachable at this stage.
                b=re.sub(term,lambda m:tag(fn+":exp_den")+" "+m[0],b)
            else:
                def replace(m):
                    # Preserve unbraced if/else association.
                    calls=re.findall(r"\b(?:t_|th_|eik_exp)[A-Za-z_0-9]*\(", m[0])
                    return "{"+tag(fn+":"+(calls[-1][:-1] if calls else "local_high"))+m[0]+"}"
                b,count=re.subn(term,replace,b)
                assert count
        parent=parent[:start]+b+parent[end:]
    # A single bitmap per instrumented call; never used to make its result.
    body="#include <stdint.h>\nstatic uint32_t rc_observation;\n"+parent
    body+="\nuint32_t rc_tag(uint32_t fn, uint32_t w, uint32_t *out) {\n"
    body+="  rc_observation=0; *out=fn?eik_tanh(w):eik_sigmoid(w); return rc_observation;\n}\n"
    assert max(names) < 32
    return body, names


def rows(history):
    fixed = PARENT.read_bytes()
    assert tools.sha(fixed)==FIXED_SHA
    c, names=annotated(fixed.decode("ascii"))
    ans = {}
    with TemporaryDirectory(prefix=".rc-gate-",dir=HERE) as td, ExitStack() as stack:
        work=Path(td)
        src=work/"profile-diag.c"
        src.write_bytes(c.encode("ascii"))
        for index,a in enumerate(ARCH):
            libpath=work/(f"instrumented-{index}"+(".dll" if os.name=="nt" else ".so"))
            sp.run([os.environ.get("CC","gcc"),"-std=c11","-O2","-shared",
                    *(["-static-libgcc"] if os.name=="nt" else ["-fPIC"]),
                    f"-DEIK_SEL={1-index}","-include",str(tools.RUNTIME/"eik.h"),
                    str(src),"-o",str(libpath)],check=True,cwd=work,
                   env={**os.environ,**dict.fromkeys(("TMP","TEMP","TMPDIR"),str(work))})
            lib=ct.CDLL(str(libpath)); stack.callback(tools.release,lib)
            calc=lib.rc_tag
            calc.argtypes=[ct.c_uint32,ct.c_uint32,ct.POINTER(ct.c_uint32)]
            calc.restype=ct.c_uint32
            out=ct.c_uint32()
            for j,f in enumerate(FN):
                ans[a,f]={}
                for w,(want,n) in history[a,f].items():
                    bits=calc(j,w,ct.byref(out))
                    assert out.value==want,(a,f,hex(w),hex(out.value),hex(want))
                    ans[a,f][w]=(bits,n,tools.weight(w))
    return ans,names,tools.sha(c.encode("ascii"))


def screen(base,data,predicate,cost,hard):
    dlog = 0.
    for (a,f), words in data.items():
        X, Y=[0.]*3,[0.]*3
        for tag, old, weights in words.values():
            new = min(old,cost) if predicate(a,f,tag,old) else old
            for j,p in enumerate(weights):
                X[j] += p*old
                Y[j] += p*new
        dlog+=sum(z*math.log(y/x) for z,x,y in zip(WEIGHT,X,Y))
        if hard:
            h=base[a][f]["hard"]["mean"]
            dlog+=WEIGHT[3]*math.log(min(1,cost/h))
    return math.exp(dlog/6)


def main():
    start=tools.stamp()
    raw=REPORT.read_bytes()
    # Only means/quantiles, not inputs, hard pools, raw sample/seed or confirm.
    o=json.loads(raw)["champions"][tools.HASH["#50"]]
    base={a:{f:{g:{k:o["targets"][a]["functions"][f][g][k] for k in ("mean","p999")}
                for g in GROUP} for f in ("sigmoid","tanh","exp")} for a in ARCH}
    assert all(1<=base[a][f][g]["mean"] for a in ARCH for f in FN for g in GROUP)
    h=tools.history()
    data,names,tag_hash=rows(h)
    signals={}
    for (a,f),words in data.items():
        by = {}
        for tid,name in [(0,"any_annotated"),*names.items()]:
            v=[(tag,n,p) for tag,n,p in words.values() if (tag & (1<<tid) if tid else tag)]
            if not v: continue
            by[name]={"n":len(v),"count_min_max":[min(x[1] for x in v),max(x[1] for x in v)],
                      "group_mass":[sum(p[j] for _,_,p in v) for j in range(3)],
                      "group_raw_cost":[sum(n*p[j] for _,n,p in v) for j in range(3)]}
        signals[f"{a}/{f}"]=by
    models={}
    for name, pred in {
        "tagged_cold":lambda a,f,tag,n:bool(tag),
        "union_with_high_cost":lambda a,f,tag,n:bool(tag) or n>=(40 if a==ARCH[0] else 55),
        "all_development_words":lambda a,f,tag,n:True,
    }.items():
        models[name]={c:{"hard_frozen":screen(base,data,pred,c,False),
                         "gift_all_hard_at_same_cost":screen(base,data,pred,c,True)}
                     for c in (1,8,10,12,16,20,24,28,32,40,48,64)}
        low, high=1.,100.
        for _ in range(35):
            m=(low+high)/2
            if screen(base,data,pred,m,True)<=.90:
                low=m
            else:
                high=m
        models[name]["conditional_k_for_ratio_0.90"]=low
    tape=b"".join(json.dumps([a,f,f"{w:08x}",t,n],separators=(",",":")).encode()+b"\n"
                 for (a,f),d in data.items() for w,(t,n,p) in d.items())
    z=gzip.compress(tape,mtime=0)
    (HERE/"tagged-development.jsonl.gz").write_bytes(z)
    r={"start":start,"end":tools.stamp(),"seed":None,
       "scope":"historical fixed #50 counts on the public dev words + #50 four-group aggregates. "
               "Address-fixed host classifier, not a benchmark or exhaustive path proof. "
               "Exp, size and tail frozen; #56 hard acceptance unchanged.",
       "commit":{"aggregate_report":"f665df78e6a9c5f03801ea1a750c24bcddcfce26",
                 "development_trace":"c7c132f4513e9b87575578536242d787c9d26813",
                 "official_kit":"5a32428ad4aa23bce737d50a738ace24ddeeed2e"},
       "sources":{"aggregate_file_sha256":tools.sha(raw),"public50_sha256":tools.HASH["#50"],
                  "engineering_grid_gzip_sha256":tools.HASH["history"],"typed_fixed_sha256":FIXED_SHA,
                  "classifier_synthesized_sha256":tag_hash,
                  "script_sha256":tools.sha(Path(__file__).read_bytes())},
       "report_group_order":GROUP,"aggregate_means_and_p999":base,"source_tags":names,
       "weighted_cost_breakdown":signals,"ratios":models,
       "tagged_trace":{"n":len(tape.splitlines()),"raw_sha256":tools.sha(tape),
                       "gzip_sha256":tools.sha(z)}}
    (HERE/"budget-receipt.json").write_bytes((json.dumps(r,indent=2)+"\n").encode("ascii"))
    print(json.dumps({n:{c:v for c,v in d.items() if c in (1,20,28,"conditional_k_for_ratio_0.90")}
                      for n,d in models.items()},indent=2))


if __name__=="__main__":
    main()
